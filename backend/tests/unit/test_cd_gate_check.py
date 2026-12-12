EXPECTED_RESULT = "passed"


def test_fails_on_purpose_to_check_the_deployment_gate() -> None:
    assert EXPECTED_RESULT == "failed"
