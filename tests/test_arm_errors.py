from rover_protocol import CONSTANTS, MessageEncoder
from rover_protocol.arm_errors import (
    ARM_ERROR_ACTION_NO_PATH,
    ARM_ERROR_ACTION_RUNNING,
    ARM_ERROR_ESTOP,
    ARM_ERROR_FLIP_NO_PATH,
    ARM_ERROR_FLIP_OCTANT,
    ARM_ERROR_FLIP_RUNNING,
    ARM_ERROR_GUIDE_LOCKED,
    ARM_ERROR_NORMAL_OCTANT,
    ARM_ERROR_NOT_READY,
    ARM_ERROR_OCTANT_REQUIRES_PLANAR,
    ARM_ERROR_PLANAR_BASE_RANGE,
    ARM_ERROR_PLANAR_EXIT_LOCKED,
    ARM_ERROR_RESTING_BUSY,
    ARM_ERROR_RESTING_DISABLED,
    ARM_ERROR_RESTING_FEEDBACK,
    ARM_ERROR_RESTING_HOMING,
    ARM_ERROR_RESTING_MOTION,
    ARM_ERROR_RESTING_PATH,
    ARM_ERROR_RESTING_PLANAR,
    ARM_ERROR_RESTING_STOP,
    ARM_ERROR_RESTING_TIMEOUT,
    ARM_ERROR_UNKNOWN_COMMAND,
    classify_failure,
    error_text,
)


def test_arm_status_roundtrip():
    encoder = MessageEncoder()
    payload = {
        "arm_error_code": ARM_ERROR_OCTANT_REQUIRES_PLANAR,
        "arm_error_arg": 5,
        "arm_error_seq": 9,
        "arm_operation_mode": 4,
        "locked_joints": 0,
        "homing_joints": 0,
        "arm_flags": 1 << 7,
    }
    encoded = encoder.encode_data(
        payload, CONSTANTS.COMPACT_MESSAGES.ARM_STATUS_ID)
    decoded, message_id = encoder.decode_data(encoded)

    assert message_id == CONSTANTS.COMPACT_MESSAGES.ARM_STATUS_ID
    assert encoder.is_from_rover(message_id)
    assert encoder.get_message_name(message_id) == "arm_status"
    assert decoded == {**payload, "arm_error_message": ""}


def test_octant_failure_is_classified_with_its_number():
    code, arg = classify_failure("Normal blocked: octant 5 requires Planar")
    assert code == ARM_ERROR_OCTANT_REQUIRES_PLANAR
    assert arg == 5
    assert "5" in error_text(code, arg)
    assert "Planar" in error_text(code, arg)


def test_flip_octant_is_distinct_from_normal_octant():
    assert classify_failure("Flip blocked: octant 3 requires planar")[0] == (
        ARM_ERROR_FLIP_OCTANT)


def test_specific_messages_win_over_the_shared_requires_planar_suffix():
    assert classify_failure(
        "Planar locked: restricted octant requires planar")[0] == (
            ARM_ERROR_PLANAR_EXIT_LOCKED)
    assert classify_failure(
        "Normal unavailable: restricted octant requires planar")[0] == (
            ARM_ERROR_NORMAL_OCTANT)


def test_simple_failures_are_classified():
    assert classify_failure("Planar needs base within +/-5 deg")[0] == (
        ARM_ERROR_PLANAR_BASE_RANGE)
    assert classify_failure("Command blocked: action is running")[0] == (
        ARM_ERROR_ACTION_RUNNING)
    assert classify_failure("Guide blocked: orientation is locked")[0] == (
        ARM_ERROR_GUIDE_LOCKED)


def test_action_driver_rejections_are_classified():
    assert classify_failure(
        "Action command 'flip' ignored: arm not initialized")[0] == (
            ARM_ERROR_NOT_READY)
    assert classify_failure(
        "Unknown action command 'wibble'")[0] == ARM_ERROR_UNKNOWN_COMMAND
    assert classify_failure(
        "Homing blocked: no safe path through restricted space")[0] == (
            ARM_ERROR_ACTION_NO_PATH)
    assert classify_failure(
        "Flip blocked: no safe path through restricted space")[0] == (
            ARM_ERROR_FLIP_NO_PATH)
    assert classify_failure(
        "Homing blocked: another action is running")[0] == (
            ARM_ERROR_ACTION_RUNNING)
    assert classify_failure(
        "Homing blocked: a flip is running")[0] == ARM_ERROR_FLIP_RUNNING
    assert classify_failure(
        "Flip blocked: another flip is running")[0] == ARM_ERROR_FLIP_RUNNING


def test_resting_rejections_get_their_own_codes():
    assert classify_failure(
        "Resting blocked: planar mode is required")[0] == (
            ARM_ERROR_RESTING_PLANAR)
    assert classify_failure(
        "Resting blocked: the arm is disabled")[0] == (
            ARM_ERROR_RESTING_DISABLED)
    assert classify_failure(
        "Resting blocked: homing is active")[0] == ARM_ERROR_RESTING_BUSY
    assert classify_failure(
        "Resting blocked: sequence already running")[0] == (
            ARM_ERROR_RESTING_BUSY)
    assert classify_failure(
        "Resting aborted: no safe path to the crouch pose")[0] == (
            ARM_ERROR_RESTING_PATH)
    assert classify_failure(
        "Resting aborted: position feedback lost")[0] == (
            ARM_ERROR_RESTING_FEEDBACK)
    assert classify_failure(
        "Resting aborted: homing did not start")[0] == (
            ARM_ERROR_RESTING_HOMING)
    assert classify_failure(
        "Resting aborted by e-stop")[0] == ARM_ERROR_ESTOP


def test_resting_joint_failures_carry_the_joint_index():
    code, arg = classify_failure(
        "Resting aborted: no motion during the start grace (joint 1 may be "
        "disabled or feedback is dead)")
    assert code == ARM_ERROR_RESTING_MOTION
    assert arg == 1

    code, arg = classify_failure(
        "Resting aborted: reached the push target without stalling "
        "(stop missing on joint 2)")
    assert code == ARM_ERROR_RESTING_STOP
    assert arg == 2

    code, arg = classify_failure(
        "Resting aborted: push timeout on joint 2")
    assert code == ARM_ERROR_RESTING_TIMEOUT
    assert arg == 2

    code, arg = classify_failure("Resting aborted: move timeout")
    assert code == ARM_ERROR_RESTING_TIMEOUT
    assert arg == 0


def test_resting_error_text_is_actionable():
    assert "planar" in error_text(ARM_ERROR_RESTING_PLANAR).lower()
    assert "joint 2" in error_text(ARM_ERROR_RESTING_STOP, 2)
    assert "joint 0" not in error_text(ARM_ERROR_RESTING_STOP, 0)
    assert "move timed out" in error_text(ARM_ERROR_RESTING_TIMEOUT, 0)
    assert error_text(ARM_ERROR_RESTING_TIMEOUT, 2).endswith("timed out")
