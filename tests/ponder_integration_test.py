"""Optional integration check: run with lichess-bot's chess dependency installed."""

import sys
import chess
import chess.engine

with chess.engine.SimpleEngine.popen_uci(sys.argv[1], timeout=10) as engine:
    assert engine.options['Ponder'].type == 'check'
    for hit in (True, False):
        board = chess.Board()
        first = engine.play(board, chess.engine.Limit(time=0.2), ponder=True, game=object())
        assert first.move in board.legal_moves
        board.push(first.move)
        assert first.ponder in board.legal_moves
        opponent = first.ponder if hit else next(m for m in board.legal_moves if m != first.ponder)
        board.push(opponent)
        second = engine.play(board, chess.engine.Limit(time=0.2), ponder=True)
        assert second.move in board.legal_moves
    engine.ping()
print('python-chess ponder hit, miss, and shutdown passed.')
