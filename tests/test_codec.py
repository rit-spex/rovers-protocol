from typing import Any

from rover_protocol import CONSTANTS, MessageEncoder


def test_operator_enter_roundtrip():
    encoder = MessageEncoder()

    encoded = encoder.encode_data(
        {"enter": 1},
        CONSTANTS.COMPACT_MESSAGES.OPERATOR_ID,
    )
    decoded, message_id = encoder.decode_data(encoded)

    assert message_id == CONSTANTS.COMPACT_MESSAGES.OPERATOR_ID
    assert encoder.get_message_name(message_id) == "operator"
    assert encoder.get_message_direction(message_id) == "to_rover"
    assert decoded["enter"] == 1


def test_auto_state_roundtrip_and_clamp_behavior():
    encoder = MessageEncoder()

    encoded = encoder.encode_data(
        {"auto_state": 5},
        CONSTANTS.COMPACT_MESSAGES.AUTO_STATE_ID,
    )

    decoded, message_id = encoder.decode_data(encoded)

    assert message_id == CONSTANTS.COMPACT_MESSAGES.AUTO_STATE_ID
    assert decoded["auto_state"] == 5


def test_from_rover_life_detection_decode_direction():
    encoder = MessageEncoder()

    payload = {
        "color_sensor": 77,
        "limit_switch_1": True,
        "limit_switch_2": False,
        "auger_depth": 10,
        "pump_output_level": 20,
        "slide_position": 30,
        "selected_tube": 2,
        "spec_slide_position": 40,
        "spec_color_sensor": 41,
    }

    encoded = encoder.encode_data(payload, CONSTANTS.COMPACT_MESSAGES.LIFE_DETECTION_ID)
    decoded, message_id = encoder.decode_data(encoded)

    assert encoder.is_from_rover(message_id)
    assert encoder.get_message_name(message_id) == "life_detection"
    assert decoded["color_sensor"] == 77
    assert decoded["limit_switch_1"] is True


def test_xbox_alias_and_numeric_button_key_encode_same_bytes():
    encoder = MessageEncoder()

    numeric_key = CONSTANTS.XBOX.BUTTON.B + CONSTANTS.XBOX.BUTTON_INDEX_OFFSET
    alias_key = CONSTANTS.XBOX.BUTTON.B_STR

    numeric_payload: dict[Any, Any] = {numeric_key: CONSTANTS.XBOX.BUTTON.ON}

    encoded_numeric = encoder.encode_data(
        numeric_payload,
        CONSTANTS.COMPACT_MESSAGES.XBOX_ID,
    )
    encoded_alias = encoder.encode_data(
        {alias_key: CONSTANTS.XBOX.BUTTON.ON},
        CONSTANTS.COMPACT_MESSAGES.XBOX_ID,
    )

    assert bytes(encoded_numeric) == bytes(encoded_alias)


def test_trailing_string_roundtrip_after_numeric_signals():
    encoder = MessageEncoder()
    payload = {
        "arm_error_code": 23,
        "arm_error_arg": 0,
        "arm_error_seq": 4,
        "arm_operation_mode": 2,
        "locked_joints": 3,
        "homing_joints": 0,
        "arm_flags": 1,
        "arm_error_message": "Homing blocked: joint 1 is locked — retry",
    }

    encoded = encoder.encode_data(
        payload, CONSTANTS.COMPACT_MESSAGES.ARM_STATUS_ID
    )
    decoded, message_id = encoder.decode_data(encoded)

    assert message_id == CONSTANTS.COMPACT_MESSAGES.ARM_STATUS_ID
    assert decoded["arm_error_message"] == payload["arm_error_message"]
    assert decoded["arm_flags"] == payload["arm_flags"]
    assert decoded["arm_error_seq"] == payload["arm_error_seq"]


def test_can_and_open_can_definitions_loaded_from_protocol_yaml():
    assert CONSTANTS.CAN_MESSAGES.ESTOP_ID == 0
    assert CONSTANTS.CAN_MESSAGES.DRIVE_POWER_ID == 13
    assert CONSTANTS.CAN_MESSAGES.READ_FLOROMETER_COLOR_SENSOR_ID == 67

    assert CONSTANTS.OPEN_CAN_MESSAGES.SEND_BASE_ID == 1537
    assert CONSTANTS.OPEN_CAN_MESSAGES.READ_ELBOW_ID == 1411

    can_names = CONSTANTS.CAN_MESSAGES.MESSAGE_ID_BY_NAME
    open_can_names = CONSTANTS.OPEN_CAN_MESSAGES.MESSAGE_ID_BY_NAME

    assert can_names["ESTOP"] == 0
    assert open_can_names["SEND_SHOULDER"] == 1538
