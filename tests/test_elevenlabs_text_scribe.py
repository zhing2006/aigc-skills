"""Offline Scribe contract tests; no credentials, dotenv files, or API calls."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from email import policy
from email.parser import BytesParser
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import httpx
from elevenlabs.types import SpeechToTextChunkResponseModel

SCRIPT = Path(__file__).resolve().parents[1] / "genix/scripts/elevenlabs-text-scribe.py"
with patch("dotenv.load_dotenv", side_effect=AssertionError("dotenv is forbidden")):
    SPEC = importlib.util.spec_from_file_location("elevenlabs_text_scribe_under_test", SCRIPT)
    scribe = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(scribe)


class TranscribeAudioTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        previous_cwd = Path.cwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, previous_cwd)
        self.enterContext(patch.dict(os.environ, {"ELEVENLABS_API_KEY": "offline-test-key"}, clear=True))
        self.enterContext(patch.object(scribe, "load_dotenv", side_effect=AssertionError("dotenv is forbidden")))
        self.enterContext(patch("builtins.print"))
        self.enterContext(patch.object(httpx.AsyncClient, "send", side_effect=AssertionError("network is forbidden")))
        self.source = self.root / "input.wav"
        self.source.write_bytes(b"offline audio fixture")
        self.output = self.root / "nested" / "result.json"
        self.result = SpeechToTextChunkResponseModel(
            language_code="zho", language_probability=0.99, text="你好，世界！ Café",
            words=[{
                "text": "你好", "start": 0.0, "end": 0.8, "type": "word",
                "speaker_id": "speaker_0", "logprob": -0.1,
                "characters": [
                    {"text": "你", "start": 0.0, "end": 0.4},
                    {"text": "好", "start": 0.4, "end": 0.8},
                ],
            }],
            transcription_id="offline-transcript", audio_duration_secs=1.5,
        )
        self.streams = []
        self.clients = []
        real_client = httpx.AsyncClient

        def make_http_client(*args, **kwargs):
            client = real_client(*args, **kwargs)
            self.clients.append(client)
            return client

        self.http_factory = self.enterContext(patch.object(scribe.httpx, "AsyncClient", side_effect=make_http_client))
        self.convert = AsyncMock(side_effect=self.convert_success)
        self.sdk = self.enterContext(patch.object(scribe, "AsyncElevenLabs"))
        self.sdk.return_value.speech_to_text.convert = self.convert

    def capture_request(self, fields):
        self.assertFalse(self.clients[-1].is_closed)
        self.assertNotEqual("file" in fields, "source_url" in fields)
        if "file" in fields:
            stream = fields["file"]
            self.assertFalse(stream.closed)
            self.assertEqual(stream.read(), self.source.read_bytes())
            self.streams.append(stream)

    async def convert_success(self, **fields):
        self.capture_request(fields)
        return self.result

    def assert_resources_closed(self):
        self.assertTrue(self.clients)
        for client in self.clients:
            self.assertTrue(client.is_closed)
        for stream in self.streams:
            self.assertTrue(stream.closed)

    async def transcribe(self, **kwargs):
        return await scribe.transcribe_audio(
            str(self.source), output_path=str(self.output), **kwargs
        )

    async def assert_rejected(self, source=None, output=None, **kwargs):
        with self.assertRaises(ValueError):
            await scribe.transcribe_audio(
                str(self.source) if source is None else source,
                output_path=str(self.output if output is None else output), **kwargs
            )
        self.sdk.assert_not_called()
        self.http_factory.assert_not_called()
        self.convert.assert_not_awaited()
        self.assertFalse(self.output.exists())

    async def test_local_defaults_json_and_request(self):
        path = await scribe.transcribe_audio(str(self.source))
        self.assertEqual(path, Path("transcript.json"))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), self.result.model_dump(mode="json", exclude_none=True))
        self.assertIn("你好".encode(), path.read_bytes())
        self.assertTrue(path.read_bytes().endswith(b"\n"))
        self.convert.assert_awaited_once()
        fields = dict(self.convert.await_args.kwargs)
        self.assertIs(fields.pop("file"), self.streams[0])
        self.assertEqual(fields, {
            "model_id": "scribe_v2", "diarize": True, "tag_audio_events": True,
            "timestamps_granularity": "word", "webhook": False, "use_multi_channel": False,
        })
        self.http_factory.assert_called_once_with(timeout=scribe.REQUEST_TIMEOUT)
        self.sdk.assert_called_once_with(api_key="offline-test-key", httpx_client=self.clients[0], timeout=scribe.REQUEST_TIMEOUT)
        self.assert_resources_closed()

    async def test_https_character_timestamps_and_keyterms(self):
        url = "https://example.invalid/audio.wav?signature=offline"
        path = await scribe.transcribe_audio(
            url, language_code=" ZHO ", num_speakers=32,
            timestamps_granularity="character", keyterms=[" Café ", "你好"],
            tag_audio_events=False, output_path=str(self.output),
        )
        self.assertEqual(path, self.output)
        self.convert.assert_awaited_once_with(
            model_id="scribe_v2", source_url=url, language_code="zho", diarize=True,
            num_speakers=32, tag_audio_events=False, timestamps_granularity="character",
            keyterms=["Café", "你好"], webhook=False, use_multi_channel=False,
        )
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload, self.result.model_dump(mode="json", exclude_none=True))
        self.assertEqual(payload["words"][0]["characters"][1], {"text": "好", "start": 0.4, "end": 0.8})
        self.assertEqual(payload["words"][0]["speaker_id"], "speaker_0")
        self.assertEqual(self.streams, [])
        self.assert_resources_closed()

    async def test_txt_contains_only_text_and_disables_diarization(self):
        path = await scribe.transcribe_audio(str(self.source), output_format="txt", diarize=False)
        self.assertEqual(path, Path("transcript.txt"))
        self.assertEqual(path.read_bytes(), (self.result.text + "\n").encode("utf-8"))
        self.assertFalse(self.convert.await_args.kwargs["diarize"])
        self.assertNotIn("num_speakers", self.convert.await_args.kwargs)
        self.assert_resources_closed()

    async def test_valid_parameter_boundaries(self):
        for language in ("en", "eng"):
            with self.subTest(language=language):
                await self.transcribe(language_code=language, num_speakers=1,
                                      keyterms=["x" * 50, "one two three four five"] + ["term"] * 998)
                fields = self.convert.await_args.kwargs
                self.assertEqual(fields["language_code"], language)
                self.assertEqual(fields["num_speakers"], 1)
                self.assertEqual(len(fields["keyterms"]), 1000)
        self.assert_resources_closed()

    async def test_invalid_options_rejected_before_client_creation(self):
        cases = [
            {"model_id": model} for model in ("scribe_v1", "scribe_v2_realtime", "other", "")
        ] + [
            {"num_speakers": value} for value in (0, -1, 33, True, False, 1.5, "2")
        ] + [
            {"diarize": False, "num_speakers": 2},
            {"output_format": "srt"}, {"timestamps_granularity": "sentence"},
        ] + [
            {"language_code": value} for value in ("", " ", "e", "english", "zh-CN", "12", "中文", "en\nx")
        ] + [
            {"keyterms": value} for value in ([], ["term"] * 1001, [""], [" "], ["x" * 51], ["one two three four five six"])
        ] + [{"keyterms": ["bad" + char]} for char in "<>{}[]\\"]
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                await self.assert_rejected(**kwargs)

    async def test_invalid_sources(self):
        empty = self.root / "empty.wav"
        empty.touch()
        sources = ["", " ", str(empty), str(self.root / "missing.wav"), str(self.root),
                   "http://example.invalid/audio", "ftp://example.invalid/audio", "https:///audio",
                   "https://user:pass@example.invalid/audio", "https://user@example.invalid/audio"]
        for source in sources:
            with self.subTest(source=source):
                await self.assert_rejected(source=source)

    async def test_oversized_file_without_allocating_gigabytes(self):
        original_stat = Path.stat
        for size in (scribe.MAX_FILE_SIZE, scribe.MAX_FILE_SIZE + 1):
            def fake_stat(path, *args, size=size, **kwargs):
                result = original_stat(path, *args, **kwargs)
                if path == self.source:
                    fields = list(result)
                    fields[6] = size
                    return os.stat_result(fields)
                return result

            with self.subTest(size=size), patch.object(Path, "stat", new=fake_stat):
                await self.assert_rejected()

    async def test_input_cannot_be_overwritten_directly_or_through_links(self):
        original = self.source.read_bytes()
        symbolic = self.root / "symbolic.json"
        symbolic.symlink_to(self.source)
        hard = self.root / "hard.json"
        os.link(self.source, hard)
        alias = self.root / "sub" / ".." / self.source.name
        (self.root / "sub").mkdir()
        for output in (self.source, alias, symbolic, hard):
            with self.subTest(output=output):
                await self.assert_rejected(output=output)
                self.assertEqual(self.source.read_bytes(), original)
        await self.assert_rejected(source=str(symbolic), output=self.source)

    async def test_directory_output_rejected(self):
        await self.assert_rejected(output=self.root)

    async def test_missing_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            await self.assert_rejected()

    async def test_api_failure_closes_resources_and_preserves_output(self):
        async def fail(**fields):
            self.capture_request(fields)
            raise RuntimeError("offline API failure")

        self.convert.side_effect = fail
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    self.output.write_bytes(b"previous result")
                with self.assertRaisesRegex(RuntimeError, "offline API failure"):
                    await self.transcribe()
                if existing:
                    self.assertEqual(self.output.read_bytes(), b"previous result")
                else:
                    self.assertFalse(self.output.exists())
                self.assert_resources_closed()

    async def test_unexpected_response_does_not_write_success_file(self):
        for result in (None, {"text": "not an SDK response"}, Mock()):
            with self.subTest(result=result):
                self.result = result
                with self.assertRaisesRegex(TypeError, "single transcript"):
                    await self.transcribe()
                self.assertFalse(self.output.exists())
                self.assert_resources_closed()

    async def test_sdk_constructor_failure_closes_resources(self):
        self.sdk.side_effect = RuntimeError("constructor failure")
        original_open = Path.open

        def tracked_open(path, *args, **kwargs):
            stream = original_open(path, *args, **kwargs)
            if path == self.source:
                self.streams.append(stream)
            return stream

        with (
            patch.object(Path, "open", new=tracked_open),
            self.assertRaisesRegex(RuntimeError, "constructor failure"),
        ):
            await self.transcribe()
        self.assertEqual(len(self.streams), 1)
        self.assert_resources_closed()
        self.convert.assert_not_awaited()
        self.assertFalse(self.output.exists())


class ScribeWireTests(unittest.IsolatedAsyncioTestCase):
    """Exercise real SDK serialization and response parsing over an in-memory wire."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.enterContext(patch.dict(os.environ, {"ELEVENLABS_API_KEY": "offline-wire-key"}, clear=True))
        self.enterContext(patch.object(scribe, "load_dotenv", side_effect=AssertionError("dotenv is forbidden")))
        self.enterContext(patch("builtins.print"))
        # Defense in depth: even an accidentally misconfigured transport cannot
        # reach the network. The MockTransport does not use AsyncHTTPTransport.
        self.enterContext(patch.object(
            httpx.AsyncHTTPTransport, "handle_async_request",
            side_effect=AssertionError("network is forbidden"),
        ))
        self.payload = {
            "language_code": "zho", "language_probability": 0.99,
            "text": "你好 Café", "words": [{
                "text": "你好", "start": 0.0, "end": 0.8,
                "type": "word", "speaker_id": "speaker_0", "logprob": -0.1,
            }], "transcription_id": "offline-wire-transcript",
        }
        self.requests = []
        self.clients = []
        self.real_http_client = httpx.AsyncClient

    def handle_request(self, request):
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.url.path, "/v1/speech-to-text")
        self.assertEqual(request.headers["xi-api-key"], "offline-wire-key")
        self.assertTrue(request.headers["content-type"].startswith("multipart/form-data;"))
        message = BytesParser(policy=policy.default).parsebytes(
            b"Content-Type: " + request.headers["content-type"].encode("ascii")
            + b"\r\nMIME-Version: 1.0\r\n\r\n" + request.content
        )
        self.assertTrue(message.is_multipart())
        fields = {}
        uploads = {}
        for part in message.iter_parts():
            self.assertEqual(part.get_content_disposition(), "form-data")
            name = part.get_param("name", header="content-disposition")
            data = part.get_payload(decode=True)
            if part.get_filename() is not None:
                self.assertNotIn(name, uploads)
                uploads[name] = (part.get_filename(), data)
            else:
                fields.setdefault(name, []).append(data.decode("utf-8"))
        self.requests.append((fields, uploads))
        return httpx.Response(200, json=self.payload)

    def make_http_client(self, *args, **kwargs):
        client = self.real_http_client(
            *args, **kwargs, transport=httpx.MockTransport(self.handle_request), trust_env=False
        )
        self.clients.append(client)
        return client

    async def run_wire(self, source):
        output = self.root / "transcript.json"
        with patch.object(scribe.httpx, "AsyncClient", side_effect=self.make_http_client):
            # AsyncElevenLabs and convert are intentionally NOT mocked. The
            # script rejects anything other than SpeechToTextChunkResponseModel,
            # so successfully saving this response also checks SDK union parsing.
            path = await scribe.transcribe_audio(
                source, diarize=False, tag_audio_events=False,
                keyterms=[" Café ", "你好", "technical term"], output_path=str(output),
            )
        self.assertEqual(path, output)
        self.assertEqual(json.loads(output.read_text(encoding="utf-8")), self.payload)
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(len(self.clients), 1)
        self.assertTrue(self.clients[0].is_closed)
        fields, uploads = self.requests[0]
        # Newer SDKs serialize unset optional JSON fields as null; 2.54 omits
        # them. Neither should activate entity processing or webhook metadata.
        for field in ("entity_detection", "entity_redaction", "webhook_metadata"):
            if field in fields:
                self.assertEqual(fields.pop(field), ["null"])
        common = {
            "model_id": ["scribe_v2"], "diarize": ["false"],
            "tag_audio_events": ["false"], "webhook": ["false"],
            "use_multi_channel": ["false"], "timestamps_granularity": ["word"],
            # Repeated form fields, not a JSON list or a Python list repr.
            "keyterms": ["Café", "你好", "technical term"],
        }
        return fields, uploads, common

    async def test_real_sdk_file_upload_wire(self):
        source = self.root / "input.wav"
        audio = b"RIFF\x00\xff\x80\r\nWAVE offline audio\x00"
        source.write_bytes(audio)
        fields, uploads, common = await self.run_wire(str(source))
        self.assertEqual(fields, common)
        self.assertNotIn("source_url", fields)
        self.assertEqual(uploads, {"file": ("input.wav", audio)})

    async def test_real_sdk_source_url_wire(self):
        url = "https://example.invalid/audio.wav?signature=a%2Bb&expires=123"
        fields, uploads, common = await self.run_wire(url)
        self.assertEqual(fields, {**common, "source_url": [url]})
        self.assertEqual(uploads, {})
        self.assertNotIn("file", fields)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, *args):
        # Execute the actual __main__ branch, but replace dotenv BEFORE runpy.
        # A fresh cwd alone is insufficient to guard against dotenv discovery.
        bootstrap = (
            "import runpy, sys; from unittest.mock import patch; "
            "script = sys.argv.pop(1); sys.argv[0] = script; "
            "dotenv_guard = patch('dotenv.load_dotenv', return_value=False); "
            "sdk_guard = patch('elevenlabs.client.AsyncElevenLabs', "
            "side_effect=AssertionError('CLI must not create an API client')); "
            "dotenv_guard.start(); sdk_guard.start(); "
            "runpy.run_path(script, run_name='__main__')"
        )
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, "-c", bootstrap, str(SCRIPT), *args],
                cwd=cwd, env={"PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
                capture_output=True, text=True, encoding="utf-8", timeout=30, check=False,
            )
            self.assertEqual(list(Path(cwd).iterdir()), [])
            return result

    def test_help_is_offline(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for option in ("scribe_v2", "--keyterm", "--no-diarize", "--timestamps-granularity", "--format"):
            self.assertIn(option, result.stdout)
        self.assertEqual(result.stderr, "")

    def test_invalid_model_is_argparse_error(self):
        result = self.run_cli("https://example.invalid/audio", "--model", "scribe_v1")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("invalid choice", result.stderr)
        self.assertIn("scribe_v1", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
