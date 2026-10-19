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


class ExportPlugin(typing.Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        pass


class CSVPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        csv_output = ""

        for _, value in data:
            if len(csv_output) > 0:
                csv_output += ","
            csv_output += value

        print("CSV Output:")
        print(csv_output)


class JSONPlugin:
    def process_output(self, data: list[tuple[int, str]]) -> None:
        json_output = "{"

        for index in range(len(data)):
            rank, value = data[index]

            if index > 0:
                json_output += ", "

            json_output += f"\"item_{rank}\": \"{value}\""

        json_output += "}"

        print("JSON Output:")
        print(json_output)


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
            print("No processor found, no data\n")
            return

        for processor in self._processors:
            print(
                f"{processor.get_name()}: "
                f"total {processor.get_total_processed()} items processed, "
                f"remaining {processor.get_remaining()} on processor"
            )

    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        for processor in self._processors:
            output_data: list[tuple[int, str]] = []
            count = 0

            while count < nb and processor.get_remaining() > 0:
                output_data.append(processor.output())
                count += 1

            if len(output_data) > 0:
                plugin.process_output(output_data)


def main() -> None:
    data_stream = DataStream()

    numeric_processor = NumericProcessor()
    text_processor = TextProcessor()
    log_processor = LogProcessor()

    csv_plugin = CSVPlugin()
    json_plugin = JSONPlugin()

    first_stream: list[typing.Any] = [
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

    second_stream: list[typing.Any] = [
        21,
        ["I love AI", "LLMs are wonderful", "Stay healthy"],
        [
            {
                "log_level": "ERROR",
                "log_message": "500 server crash",
            },
            {
                "log_level": "NOTICE",
                "log_message": "Certificate expires in 10 days",
            },
        ],
        [32, 42, 64, 84, 128, 168],
        "World hello",
    ]

    print("=== Code Nexus - Data Pipeline ===\n")
    print("Initialize Data Stream...\n")
    data_stream.print_processors_stats()

    print("Registering Numeric Processors")
    data_stream.register_processor(numeric_processor)
    data_stream.register_processor(text_processor)
    data_stream.register_processor(log_processor)

    print(f"\nSend first batch of data on stream: {first_stream}")
    data_stream.process_stream(first_stream)
    data_stream.print_processors_stats()

    print("Send 3 processed data from each processor to a CSV plugin:")
    data_stream.output_pipeline(3, csv_plugin)
    data_stream.print_processors_stats()

    print("Send the same batch again")
    data_stream.process_stream(second_stream)
    data_stream.print_processors_stats()

    print("Send 5 processed data from each processor to a JSON plugin:")
    data_stream.output_pipeline(5, json_plugin)

    data_stream.print_processors_stats()


main()
