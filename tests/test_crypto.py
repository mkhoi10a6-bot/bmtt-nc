import json
import unittest

import ecc_crypto
import transposition_cipher


class TranspositionTests(unittest.TestCase):
    def test_round_trip_unicode_and_spaces(self):
        plaintext = "Bảo mật thông tin nâng cao — HUTECH 2026"
        for key in (2, 4, 7):
            ciphertext = transposition_cipher.encrypt(plaintext, key)
            self.assertNotEqual(ciphertext, plaintext)
            self.assertEqual(transposition_cipher.decrypt(ciphertext, key), plaintext)

    def test_empty_key_rejected(self):
        with self.assertRaises(ValueError):
            transposition_cipher.encrypt("abc", 0)


class EccTests(unittest.TestCase):
    def test_key_is_on_curve_and_round_trip(self):
        private, public = ecc_crypto.generate_keypair()
        self.assertTrue(ecc_crypto.is_on_curve(ecc_crypto.decode_point(public)))
        plaintext = "Xin chào HUTECH 🔐"
        package = ecc_crypto.encrypt(plaintext, public)
        self.assertEqual(ecc_crypto.decrypt(package, private), plaintext)

    def test_tampering_is_detected(self):
        private, public = ecc_crypto.generate_keypair()
        package = json.loads(ecc_crypto.encrypt("du lieu", public))
        package["tag"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Xác thực thất bại"):
            ecc_crypto.decrypt(json.dumps(package), private)

    def test_wrong_private_key_is_rejected(self):
        _, public = ecc_crypto.generate_keypair()
        wrong_private, _ = ecc_crypto.generate_keypair()
        package = ecc_crypto.encrypt("secret", public)
        with self.assertRaises(ValueError):
            ecc_crypto.decrypt(package, wrong_private)

    def test_ecdsa_sign_and_verify(self):
        private, public = ecc_crypto.generate_keypair()
        signature = ecc_crypto.sign("HUTECH", private)
        self.assertTrue(ecc_crypto.verify("HUTECH", signature, public))
        self.assertFalse(ecc_crypto.verify("HUTECH da sua", signature, public))


if __name__ == "__main__":
    unittest.main()
