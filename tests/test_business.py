from app.business import DeviceStateManager

def test_first_message_sets_state():
    mgr = DeviceStateManager()
    msg = {'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': '2025-01-01T00:00:00Z', 'P_F_CNT': 1}
    summary = mgr.process_message(msg)
    assert summary['device_id'] == 'dev1'
    assert summary['total_messages_received'] == 1
    assert summary['status'] == 'OK'
    assert summary['last_f_cnt'] == 1

def test_counter_reset_detected():
    mgr = DeviceStateManager()
    mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't1', 'P_F_CNT': 100})
    summary = mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't2', 'P_F_CNT': 5})
    assert summary['status'] == 'COUNTER_RESET'

def test_missing_frames_detected():
    mgr = DeviceStateManager(missing_frames_threshold=10)
    mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't1', 'P_F_CNT': 10})
    summary = mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't2', 'P_F_CNT': 25})
    assert summary['status'] == 'MISSING_FRAMES'

def test_no_missing_frames_within_threshold():
    mgr = DeviceStateManager(missing_frames_threshold=10)
    mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't1', 'P_F_CNT': 10})
    summary = mgr.process_message({'P_DEVICE_ID': 'dev1', 'P_RECEIVED_AT': 't2', 'P_F_CNT': 18})
    assert summary['status'] == 'OK'
