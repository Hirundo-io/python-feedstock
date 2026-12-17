"""Check the CVE-2026-19552 fix in ``ssl.get_server_certificate``.

The certificates are CPython's ``keycert3.pem`` (issued to ``localhost``) and its
issuing CA ``pycacert.pem``, copied from the fix commit's ``Lib/test/certdata``.
"""

import socket
import ssl
import threading
import unittest
from pathlib import Path

CERTDATA = Path(__file__).resolve().parent / "certdata"
SERVER_CERT = CERTDATA / "keycert3.pem"
SIGNING_CA = CERTDATA / "pycacert.pem"


class GetServerCertificateHostnameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(SERVER_CERT)
        cls.listener = socket.create_server(("127.0.0.1", 0))
        cls.port = cls.listener.getsockname()[1]
        cls.server = threading.Thread(target=cls.serve, args=(context,), daemon=True)
        cls.server.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.listener.close()

    @classmethod
    def serve(cls, context: ssl.SSLContext) -> None:
        while True:
            try:
                connection, _ = cls.listener.accept()
            except OSError:
                return
            with connection:
                try:
                    with context.wrap_socket(connection, server_side=True):
                        pass
                except (OSError, ssl.SSLError):
                    pass

    def test_matching_hostname_returns_certificate(self) -> None:
        pem = ssl.get_server_certificate(("localhost", self.port), ca_certs=str(SIGNING_CA))
        self.assertIn("BEGIN CERTIFICATE", pem)

    def test_other_hostname_is_refused(self) -> None:
        with self.assertRaises(ssl.SSLCertVerificationError):
            ssl.get_server_certificate(("127.0.0.1", self.port), ca_certs=str(SIGNING_CA))


if __name__ == "__main__":
    unittest.main()
