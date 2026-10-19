from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, model_validator, ValidationError


class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def validate_contact_rules(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')

        if (
            self.contact_type == ContactType.PHYSICAL
            and not self.is_verified
        ):
            raise ValueError("Physical contact reports must be verified")

        if (
            self.contact_type == ContactType.TELEPATHIC
            and self.witness_count < 3
        ):
            raise ValueError(
                "Telepathic contact requires at least 3 witnesses"
            )

        if self.signal_strength > 7.0 and not self.message_received:
            raise ValueError(
                "Strong signals should include received messages"
            )

        return self


def display_contact(contact: AlienContact) -> None:
    print("Valid contact report:")
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count} People")

    if contact.message_received:
        print(f"Message: '{contact.message_received}'\n")


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 40)

    contact = AlienContact(
        contact_id="AC_1450_000",
        timestamp=datetime(1450, 1, 1, 1, 1, 1),
        location="Ancient Egypt; Jebel Barkal, Lower Egypt",
        contact_type=ContactType.VISUAL,
        signal_strength=9.9,
        duration_minutes=1440,
        witness_count=100,
        message_received="A star came down to set fire"
        "to Thutmose's adversaries.",
    )

    display_contact(contact)

    print("=" * 40)
    print("Expected validation error:")

    try:
        AlienContact(
            contact_id="AC_BAD_001",
            timestamp=datetime(2024, 6, 12, 23, 0, 0),
            location="Unknown sector",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=5.0,
            duration_minutes=10,
            witness_count=1,
        )
    except ValidationError as error:
        for issue in error.errors():
            print(issue["msg"])


if __name__ == "__main__":
    main()
