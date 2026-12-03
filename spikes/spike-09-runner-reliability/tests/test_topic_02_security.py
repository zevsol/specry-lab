import io
import logging
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_01_security import REDACTED, TRUNCATED, SafeLogFormatter


SYNTHETIC_TOKEN = "synth-t02-credential-7b28f0c1-NOT-A-REAL-TOKEN"
CREDENTIAL_FRAGMENTS = (
    SYNTHETIC_TOKEN,
    "synth-t02-credential",
    "7b28f0c1",
    "NOT-A-REAL-TOKEN",
)


class Topic02SecurityTests(unittest.TestCase):
    def capture_log(self, max_bytes, emit):
        stream = io.StringIO()
        logger = logging.Logger("synthetic-topic-02-security", level=logging.INFO)
        handler = logging.StreamHandler(stream)
        handler.terminator = ""
        handler.setFormatter(
            SafeLogFormatter(
                tokens=(SYNTHETIC_TOKEN,),
                max_bytes=max_bytes,
                fmt="%(levelname)s:%(message)s\n",
            )
        )
        logger.addHandler(handler)
        try:
            emit(logger)
            return stream.getvalue()
        finally:
            logger.removeHandler(handler)
            handler.close()

    def assert_credentials_absent(self, output):
        for fragment in CREDENTIAL_FRAGMENTS:
            with self.subTest(fragment_index=CREDENTIAL_FRAGMENTS.index(fragment)):
                self.assertFalse(
                    fragment in output,
                    "a synthetic credential fragment appeared in log output",
                )

    def test_log_formatter_redacts_message_and_exception_credentials(self):
        def emit(logger):
            logger.info("parallel stdout token=%s", SYNTHETIC_TOKEN)
            try:
                raise RuntimeError(f"synthetic topic-02 failure: {SYNTHETIC_TOKEN}")
            except RuntimeError:
                logger.exception("captured synthetic topic-02 failure")

        output = self.capture_log(max_bytes=8192, emit=emit)

        self.assert_credentials_absent(output)
        self.assertEqual(2, output.count(REDACTED))
        self.assertIn("RuntimeError", output)

    def test_log_formatter_redacts_before_truncating_stdout(self):
        output = self.capture_log(
            max_bytes=96,
            emit=lambda logger: logger.info(
                "parallel stdout:%s", "x" * 50 + SYNTHETIC_TOKEN + "y" * 200
            ),
        )

        self.assert_credentials_absent(output)
        self.assertLessEqual(len(output.encode("utf-8")), 96)
        self.assertTrue(output.endswith(TRUNCATED))

    def test_log_formatter_truncates_utf8_stdout_at_byte_limit(self):
        output = self.capture_log(
            max_bytes=80,
            emit=lambda logger: logger.info("parallel stdout:%s", "并行" * 80),
        )

        self.assertLessEqual(len(output.encode("utf-8")), 80)
        self.assertTrue(output.endswith(TRUNCATED))
        self.assertNotIn("�", output)


if __name__ == "__main__":
    unittest.main()
