from dataclasses import dataclass, field
from typing import Dict, Optional

@dataclass
class DeviceState:
    device_id: str
    total_messages_received: int = 0
    last_received_at: Optional[str] = None
    last_f_cnt: Optional[int] = None

class DeviceStateManager:
    def __init__(self, missing_frames_threshold: int = 10):
        self.states: Dict[str, DeviceState] = {}
        self.missing_frames_threshold = missing_frames_threshold

    def process_message(self, message: dict):
        '''
        Process a single message dict and update device state.
        Returns a summary dict with status:
         - OK
         - COUNTER_RESET (if new_f_cnt < previous)
         - MISSING_FRAMES (if gap > threshold)
        '''
        device_id = message.get("P_DEVICE_ID")
        recv_at = message.get("P_RECEIVED_AT")
        f_cnt_raw = message.get("P_F_CNT")
        try:
            f_cnt = int(f_cnt_raw) if f_cnt_raw is not None else None
        except Exception:
            f_cnt = None

        if device_id is None:
            raise ValueError("message missing P_DEVICE_ID")

        state = self.states.get(device_id)
        if state is None:
            state = DeviceState(device_id=device_id)
            self.states[device_id] = state

        status = "OK"
        # Update counters
        state.total_messages_received += 1
        state.last_received_at = recv_at

        if f_cnt is None:
            # can't do frame count checks
            state.last_f_cnt = None
            status = "OK"
        else:
            if state.last_f_cnt is None:
                # first fcnt observed
                state.last_f_cnt = f_cnt
                status = "OK"
            else:
                if f_cnt < state.last_f_cnt:
                    status = "COUNTER_RESET"
                elif (f_cnt - state.last_f_cnt) > self.missing_frames_threshold:
                    status = "MISSING_FRAMES"
                else:
                    status = "OK"
                state.last_f_cnt = f_cnt

        return {
            "device_id": device_id,
            "total_messages_received": state.total_messages_received,
            "last_received_at": state.last_received_at,
            "last_f_cnt": state.last_f_cnt,
            "status": status
        }
