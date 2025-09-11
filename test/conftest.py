import configparser
import logging
import os
import sys
import pytest 
import moto
import boto3

## Moto

# Get the log level form the environment variable or default to INFO
log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
logging.getLogger("strands").setLevel(log_level)
logging.basicConfig(format="%(levelname)s | %(name)s | %(message)s", handlers=[logging.StreamHandler(stream=sys.stdout)])

@pytest.fixture
def moto_env(monkeypatch):
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "test")
    monkeypatch.setenv("AWS_SECRET_AcCESS_KEY", "test")
    monkeypatch.setenv("AWS_SECURITY_TOKEN", "test")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-west-2")
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    monkeypatch.setenv("OTEL_EXPORTER_OTLP_HEADERS", raising=False)

@pytest.fixture
def moto_mock_aws():
    with moto.mock_aws():
        yield
@pytest.fixture
def moto_cloudwatch_client():
    return boto3.client("cloudwatch")

# Boto3

@pytest.fixture
def boto3_profile_name():
    return "test_profile"

@pytest.fixture
def boto3_profile(boto3_profile_name):
    config = configparser.ConfigParser()
    config[boto3_profile_name] = {
        "aws_access_key_id": "test",
        "aws_secret_access_key": "test",
    }
    return config

@pytest.fixture
def boto3_profile_path(boto3_profile, tmp_path, monkeypatch):
    path = tmp_path / ".aws/credentials"
    path.parent.mkdir(exist_ok=True)
    with path.open("w") as fp:
        boto3_profile.write(fp)

    monkeypatch.setenv("AWS_SHARED_CREDENTIALS_FILE", str(path))
    return path


## Async 

@pytest.fixture(scope="session")
def agenerator():
    async def _agenerator(items):
        for item in items:
            yield item
    return _agenerator

@pytest.fixture(scope="session")
def alist():
    async def _alist(items):
        # This will consume the entire async generator at once and may use a lot of memory for large inputs.
        # For large datasets, consider processing items in a streaming fashion instead.
        return [item async for item in items]
    return _alist

# Iteratools
@pytest.fixture(scope="session")
def generate():
    def _generate(generator):
        events = []
        try:
            while True:
                event = next(generator)
                events.append(event)
        except StopIteration as stop:
            return events, stop.value
    return _generate