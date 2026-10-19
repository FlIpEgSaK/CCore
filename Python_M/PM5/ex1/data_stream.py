import abc
import typing


class DataProcessor(abc.ABC):
    def __init__(self, name: str) -> None:
        self._name = name
        self._data: list[str] = []
        self._rank: int = 0
        self._total_processed: int = 0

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

    def get_name(self) -> str:
        return self._name

    def get_total_processed(self) -> int:
        return self._total_processed

    def get_remaining(self) -> int:
        return len(self._data)


class NumericProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Numeric Processor")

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
                self._total_processed += 1
        else:
            self._data.append(str(data))
            self._total_processed += 1


class TextProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Text Processor")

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
                self._total_processed += 1
        else:
            self._data.append(data)
            self._total_processed += 1


class LogProcessor(DataProcessor):
    def __init__(self) -> None:
        super().__init__("Log Processor")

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
                self._total_processed += 1
        else:
            self._data.append(
                data["log_level"] + ": " + data["log_message"]
            )
            self._total_processed += 1


class DataStream:
    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self._processors.append(proc)

    def process_stream(self, stream: list[typing.Any]) -> None:
        for element in stream:
            processed = False

            for processor in self._processors:
                if processor.validate(element):
                    processor.ingest(element)
                    processed = True
                    break

            if not processed:
                print(
                    "DataStream error - Can't process element in stream: "
                    f"{element}"
                )

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")

        if len(self._processors) == 0:
            print("No processor found, no data")
            return

        for processor in self._processors:
            print(
                f"{processor.get_name()}: "
                f"total {processor.get_total_processed()} items processed, "
                f"remaining {processor.get_remaining()} on processor"
            )


def main() -> None:
    print("=== Code Nexus - Data Stream ===")

    data_stream = DataStream()

    numeric_processor = NumericProcessor()
    text_processor = TextProcessor()
    log_processor = LogProcessor()

    stream: list[typing.Any] = [
        "Hello world",
        [3.14, -1, 2.71],
        [
            {
                "log_level": "WARNING",
                "log_message": "Telnet access! Use ssh instead",
            },
            {
                "log_level": "INFO",
                "log_message": "User wil is connected",
            },
        ],
        42,
        ["Hi", "five"],
    ]

    print("Initialize Data Stream...")
    data_stream.print_processors_stats()

    print("Registering Numeric Processor")
    data_stream.register_processor(numeric_processor)

    print(f"Send first batch of data on stream: {stream}")
    data_stream.process_stream(stream)
    data_stream.print_processors_stats()

    print("Registering other data processors")
    data_stream.register_processor(text_processor)
    data_stream.register_processor(log_processor)

    print("Send the same batch again")
    data_stream.process_stream(stream)
    data_stream.print_processors_stats()

    print(
        "Consume some elements from the data processors: "
        "Numeric 3, Text 2, Log 1"
    )

    for _ in range(3):
        numeric_processor.output()

    for _ in range(2):
        text_processor.output()

    log_processor.output()

    data_stream.print_processors_stats()


main()
