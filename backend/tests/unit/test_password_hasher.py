from app.core.security import BcryptPasswordHasher

FAST_ROUNDS = 4


def test_hash_returns_a_bcrypt_hash_that_verifies_the_password() -> None:
    hasher = BcryptPasswordHasher(rounds=FAST_ROUNDS)

    password_hash = hasher.hash("correct-horse")

    assert password_hash.startswith("$2b$")
    assert hasher.verify("correct-horse", password_hash)


def test_verify_rejects_a_wrong_password() -> None:
    hasher = BcryptPasswordHasher(rounds=FAST_ROUNDS)

    password_hash = hasher.hash("correct-horse")

    assert not hasher.verify("wrong-horse", password_hash)
