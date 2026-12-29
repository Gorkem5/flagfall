from .timecontrol import FISCHER, DELAY, BRONSTEIN

WHITE = 0
BLACK = 1


class Clock:
    """Two sided chess clock. Times are floats in seconds."""

    def __init__(self, tc):
        self.tc = tc
        self.left = [tc.initial, tc.initial]
        self.moves = [0, 0]
        self.flagged = None  # side that ran out of time

    def move(self, side, spent):
        """Charge `spent` seconds to `side`. Returns False if that side flagged."""
        if self.flagged is not None:
            raise RuntimeError("clock already flagged")
        st = self.tc.stage_for(self.moves[side])
        left = self.left[side]

        if st.mode == DELAY:
            charge = max(0.0, spent - st.amount)
        else:
            charge = spent

        if charge > left:
            self.left[side] = 0.0
            self.flagged = side
            return False

        left -= charge
        if st.mode == FISCHER:
            left += st.amount
        elif st.mode == BRONSTEIN:
            left += min(spent, st.amount)

        self.moves[side] += 1
        # stage boundary: next stage's time gets added
        idx = self.tc.stage_index(self.moves[side])
        if idx != self.tc.stage_index(self.moves[side] - 1):
            left += self.tc.stages[idx].base
        self.left[side] = left
        return True

    def free_time(self, side):
        """How long `side` can think on the next move before flagging."""
        st = self.tc.stage_for(self.moves[side])
        extra = st.amount if st.mode in (DELAY,) else 0.0
        return self.left[side] + extra
