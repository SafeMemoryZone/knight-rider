#ifndef POSITION_HPP
#define POSITION_HPP

#include <cstdint>
#include <string>
#include <vector>

#include "misc.hpp"
#include "move.hpp"

// undo info for a single move
struct UndoInfo {
	Bitboard epSquare;
	Move move;
	int halfmoveClock;
	uint8_t castlingRights;
	uint8_t capturedType;
	uint64_t hash;
};

// chess position representation
struct Position {
	static Position fromFen(const std::string &fen, bool &success) noexcept;

	Position(void);

	bool operator==(const Position &other) const noexcept;

	std::string toFen(void) const;
	void makeMove(Move move);
	void undoMove(void);
	void resetPly(void);

	// draw detection
	void saveHash(void) noexcept;
	bool is50MoveDraw(void) const noexcept;
	bool isInsufficientMaterial(void) const noexcept;
	bool isRepetition(void) const noexcept;

	// board state
	Bitboard occForColor[2];
	Bitboard pieces[12];
	Bitboard epSquare;
	int rule50;
	uint8_t castlingRights;
	uint8_t usColor;
	uint8_t oppColor;

	uint64_t hash;

	int ply = 0;

	// Since we reset ply at the start of each search, we loose information about previous zobrist
	// hashes that we need for three-fold repetition detection. All other hashs are stored in the
	// undo stack
	std::vector<uint64_t> hashHistory;

   private:
	UndoInfo undoStack[MAX_PLY];

	template <int UsColor>
	void makeMoveT(Move move);
	template <int UsColor>
	void undoMoveT(void);

	uint64_t computeHash(void);
};

#endif  // POSITION_HPP
