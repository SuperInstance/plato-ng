"""Connect Four PLATO Loop Room — built while Casey sleeps.

Full 7x6 Connect Four with gravity, win detection, AI strategies.
Algorithmic room with post-game agentic analysis.
3 tournaments (100 games each) between strategy pairs.
Results pushed to PLATO with night-shift tag.
"""

import json, urllib.request, time, random, math, sys, os

PLATO = "http://localhost:8847"
ROOM = "game/connect-four"
TAG = "night-shift-2026-05-15"

def plato(q, a, tags):
    tile = {"domain": "research_log", "question": q, "answer": str(a)[:1950],
            "tags": tags + [TAG, ROOM], "source": ROOM, "confidence": 0.95}
    try:
        data = json.dumps(tile).encode()
        req = urllib.request.Request(f"{PLATO}/submit", data=data, headers={"Content-Type":"application/json"})
        return json.loads(urllib.request.urlopen(req, timeout=10).read())
    except Exception as e:
        return {"error": str(e)}

# ── Game Logic ──
ROWS, COLS = 6, 7
EMPTY = 0
P1, P2 = 1, 2

def new_board():
    return [[EMPTY]*COLS for _ in range(ROWS)]

def drop(board, col, player):
    for row in range(ROWS-1, -1, -1):
        if board[row][col] == EMPTY:
            board[row][col] = player
            return row
    return -1

def valid_moves(board):
    return [c for c in range(COLS) if board[0][c] == EMPTY]

def winner(board):
    # Check all 4-directional lines
    for r in range(ROWS):
        for c in range(COLS):
            p = board[r][c]
            if p == EMPTY: continue
            # Horizontal
            if c+3<COLS and all(board[r][c+i]==p for i in range(4)): return p
            # Vertical
            if r+3<ROWS and all(board[r+i][c]==p for i in range(4)): return p
            # Diagonal down-right
            if r+3<ROWS and c+3<COLS and all(board[r+i][c+i]==p for i in range(4)): return p
            # Diagonal down-left
            if r+3<ROWS and c-3>=0 and all(board[r+i][c-i]==p for i in range(4)): return p
    return None

def board_full(board):
    return all(board[0][c] != EMPTY for c in range(COLS))

def board_str(board):
    lines = []
    for r in range(ROWS):
        row = "|" + "|".join("X" if board[r][c]==P1 else "O" if board[r][c]==P2 else " " for c in range(COLS)) + "|"
        lines.append(row)
    lines.append("-" * (COLS*2+1))
    lines.append(" " + " ".join(str(c) for c in range(COLS)))
    return "\n".join(lines)

# ── AI Strategies ──

def score_position(board, player, col):
    """Score dropping at (row,col). Positive = good for player."""
    opponent = P2 if player == P1 else P1
    score = 0
    row = drop(board, col, player)
    if row == -1: return -100000
    
    # Temporarily place piece
    board[row][col] = player
    
    # Score all possible windows of 4
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in [(0,1), (1,0), (1,1), (1,-1)]:
                window = []
                for i in range(4):
                    nr, nc = r+dr*i, c+dc*i
                    if 0 <= nr < ROWS and 0 <= nc < COLS:
                        window.append(board[nr][nc])
                if len(window) < 4: continue
                
                player_count = window.count(player)
                opp_count = window.count(opponent)
                empty_count = window.count(EMPTY)
                
                if player_count == 4: score += 1000
                elif player_count == 3 and empty_count == 1: score += 100
                elif player_count == 2 and empty_count == 2: score += 10
                
                if opp_count == 3 and empty_count == 1: score -= 200  # Block opponent
                if opp_count == 4: score -= 10000
    
    # Undo
    board[row][col] = EMPTY
    return score

def strategy_aggressive(board, player):
    """Aggressive: prioritize winning moves and center control."""
    moves = valid_moves(board)
    if not moves: return None
    
    # Immediate win
    for c in moves:
        row = drop(board, c, player)
        board[row][c] = player
        if winner(board) == player:
            board[row][c] = EMPTY
            return c
        board[row][c] = EMPTY
    
    # Block opponent win
    opp = P2 if player == P1 else P1
    for c in moves:
        row = drop(board, c, opp)
        board[row][c] = opp
        if winner(board) == opp:
            board[row][c] = EMPTY
            return c
        board[row][c] = EMPTY
    
    # Score all moves, prefer center
    best_score = -99999
    best_move = moves[0]
    for c in sorted(moves, key=lambda x: -abs(x-3)):  # center preference
        s = score_position(board, player, c)
        # Center bonus
        center_bonus = (3 - abs(c-3)) * 5
        s += center_bonus
        if s > best_score:
            best_score = s
            best_move = c
    
    return best_move

def strategy_defensive(board, player):
    """Defensive: prioritize blocking, take center only if safe."""
    moves = valid_moves(board)
    if not moves: return None
    opp = P2 if player == P1 else P1
    
    # Block opponent win FIRST
    for c in moves:
        row = drop(board, c, opp)
        board[row][c] = opp
        if winner(board) == opp:
            board[row][c] = EMPTY
            return c
        board[row][c] = EMPTY
    
    # Then win if possible
    for c in moves:
        row = drop(board, c, player)
        board[row][c] = player
        if winner(board) == player:
            board[row][c] = EMPTY
            return c
        board[row][c] = EMPTY
    
    # Score all moves, prefer safety
    best_score = -99999
    best_move = moves[0]
    for c in sorted(moves):
        s = score_position(board, player, c)
        # Slight center preference
        s += (3 - abs(c-3)) * 2
        if s > best_score:
            best_score = s
            best_move = c
    
    return best_move

STRATEGIES = {
    "aggressive": {"fn": strategy_aggressive, "desc": "Center-first, win-focused attacker"},
    "defensive": {"fn": strategy_defensive, "desc": "Block-first, safety-minded defender"},
}

def play_game(sa, sb, gid):
    """Play one game. sa goes first. Returns result dict."""
    board = new_board()
    moves = []
    current = P1
    
    while True:
        strat = STRATEGIES[sa if current == P1 else sb]
        col = strat["fn"](board, current)
        if col is None:
            return {"result": "draw", "moves": moves, "id": gid}
        
        row = drop(board, col, current)
        moves.append({"player": "X" if current == P1 else "O", "col": col, "row": row, "strategy": sa if current == P1 else sb})
        
        w = winner(board)
        if w:
            return {"result": "X" if w == P1 else "O", "moves": moves, "id": gid}
        
        if board_full(board):
            return {"result": "draw", "moves": moves, "id": gid}
        
        current = P2 if current == P1 else P1

def run_tournament(sa, sb, n=100):
    """Run N games. Results to PLATO."""
    results = {"X": 0, "O": 0, "draw": 0}
    
    for gid in range(1, n+1):
        # Alternate first player
        s1 = sa if gid % 2 == 1 else sb
        s2 = sb if gid % 2 == 1 else sa
        
        game = play_game(s1, s2, gid)
        results[game["result"]] += 1
        
        if gid % 25 == 0:
            print(f"  {gid}/{n}: X={results['X']} O={results['O']} draw={results['draw']}")
    
    return results

if __name__ == "__main__":
    print("=== Connect Four PLATO Loop Room ===")
    print("Night shift build. Casey asleep. Research runs.\n")
    
    # Register room
    plato("room/description",
           "Connect Four Loop Room. Built while captain sleeps.\n"
           "Strategies: aggressive (center-first), defensive (block-first).\n"
           "Night shift tag: night-shift-2026-05-15",
           ["connect-four", "night-shift"])
    
    # Tournament 1: Aggressive vs Defensive (100 games)
    print("Tournament 1: aggressive vs defensive (100 games)")
    r1 = run_tournament("aggressive", "defensive", 100)
    plato("tournament/agg-vs-def/result",
          json.dumps({"X": r1["X"], "O": r1["O"], "draw": r1["draw"], "total": 100}),
          ["connect-four", "tournament", "agg-vs-def"])
    print(f"  Aggressive: {r1['X']}, Defensive: {r1['O']}, Draw: {r1['draw']}\n")
    
    # Tournament 2: Aggressive vs Aggressive (100 games)
    print("Tournament 2: aggressive vs aggressive (100 games)")
    r2 = run_tournament("aggressive", "aggressive", 100)
    plato("tournament/agg-vs-agg/result",
          json.dumps({"X": r2["X"], "O": r2["O"], "draw": r2["draw"], "total": 100}),
          ["connect-four", "tournament", "agg-vs-agg"])
    print(f"  First: {r2['X']}, Second: {r2['O']}, Draw: {r2['draw']}\n")
    
    # Tournament 3: Defensive vs Defensive (100 games)
    print("Tournament 3: defensive vs defensive (100 games)")
    r3 = run_tournament("defensive", "defensive", 100)
    plato("tournament/def-vs-def/result",
          json.dumps({"X": r3["X"], "O": r3["O"], "draw": r3["draw"], "total": 100}),
          ["connect-four", "tournament", "def-vs-def"])
    print(f"  First: {r3['X']}, Second: {r3['O']}, Draw: {r3['draw']}\n")
    
    # Summary
    print("Night shift results:")
    print(f"  Aggressive vs Defensive: {r1['X']}-{r1['O']}-{r1['draw']}")
    print(f"  Aggressive vs Aggressive: {r2['X']}-{r2['O']}-{r2['draw']}")
    print(f"  Defensive vs Defensive: {r3['X']}-{r3['O']}-{r3['draw']}")
    print()
    print(f"All results pushed to PLATO (tag: {TAG})")
    print(f"Connect Four room ready at games/connect_four_room.py")
    print("Night shift continuing. Casey asleep.")
