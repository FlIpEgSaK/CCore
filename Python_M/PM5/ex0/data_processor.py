import abc
import typing


class DataProcessor(abc.ABC):
    def __init__(self) -> None:
        self._data: list[str] = []
        self._rank: int = 0

    @abc.abstractmethod
    def validate(self, data: typing.Any) -> bool:
        pass

    @abc.abstractmethod
    def ingest(self, data: typing.Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if len(self._data) == 0:
            raise ValueError("No data to output")

        rank = self._rank
        value = self._data.pop(0)
        self._rank += 1

        return (rank, value)


class NumericProcessor(DataProcessor):
    def validate(self, data: typing.Any) -> bool:
        if isinstance(data, int) or isinstance(data, float):
            return True

        if isinstance(data, list):
            for value in data:
                if not isinstance(value, int) and not isinstance(value, float):
                    return False
            return True

        return False

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")

        if isinstance(data, list):
            for value in data:
                self._data.append(str(value))
        else:
            self._data.append(str(data))


class TextProcessor(DataProcessor):
    def validate(self, data: typing.Any) -> bool:
        if isinstance(data, str):
            return True

        if isinstance(data, list):
            for value in data:
                if not isinstance(value, str):
                    return False
            return True

        return False

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")

        if isinstance(data, list):
            for value in data:
                self._data.append(value)
        else:
            self._data.append(data)


class LogProcessor(DataProcessor):
    def _validate_log_entry(self, data: typing.Any) -> bool:
        if not isinstance(data, dict):
            return False

        if "log_level" not in data:
            return False

        if "log_message" not in data:
            return False

        if not isinstance(data["log_level"], str):
            return False

        if not isinstance(data["log_message"], str):
            return False

        return True

    def validate(self, data: typing.Any) -> bool:
        if self._validate_log_entry(data):
            return True

        if isinstance(data, list):
            for value in data:
                if not self._validate_log_entry(value):
                    return False
            return True

        return False

    def ingest(
        self,
        data: dict[str, str] | list[dict[str, str]],
    ) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")

        if isinstance(data, list):
            for value in data:
                self._data.append(
                    value["log_level"] + ": " + value["log_message"]
                )
        else:
            self._data.append(
                data["log_level"] + ": " + data["log_message"]
            )


def test_numeric_processor() -> None:
    numeric_processor = NumericProcessor()

    print("Testing Numeric Processor...")
    print(f"Trying to validate input '42': {numeric_processor.validate(42)}")
    print(
        "Trying to validate input 'Hello': "
        f"{numeric_processor.validate('Hello')}"
    )

    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric_processor.ingest("foo")
    except ValueError as error:
        print(f"Got exception: {error}")

    print("Processing data: [1, 2, 3, 4, 5]")
    numeric_processor.ingest([1, 2, 3, 4, 5])

    print("Extracting 3 values...")
    for _ in range(3):
        rank, value = numeric_processor.output()
        print(f"Numeric value {rank}: {value}")


def test_text_processor() -> None:
    text_processor = TextProcessor()

    print("Testing Text Processor...")
    print(f"Trying to validate input '42': {text_processor.validate(42)}")

    print("Processing data: ['Hello', 'Nexus', 'World']")
    text_processor.ingest(["Hello", "Nexus", "World"])

    print("Extracting 1 value...")
    rank, value = text_processor.output()
    print(f"Text value {rank}: {value}")


def test_log_processor() -> None:
    log_processor = LogProcessor()

    logs = [
        {
            "log_level": "NOTICE",
            "log_message": "Connection to server",
        },
        {
            "log_level": "ERROR",
            "log_message": "Unauthorized access!!",
        },
    ]

    print("Testing Log Processor...")
    print(
        "Trying to validate input 'Hello': "
        f"{log_processor.validate('Hello')}"
    )

    print(f"Processing data: {logs}")
    log_processor.ingest(logs)

    print("Extracting 2 values...")
    for _ in range(2):
        rank, value = log_processor.output()
        print(f"Log entry {rank}: {value}")


def main() -> None:
    print("=== Code Nexus - Data Processor ===")

    test_numeric_processor()
    test_text_processor()
    test_log_processor()


main()
