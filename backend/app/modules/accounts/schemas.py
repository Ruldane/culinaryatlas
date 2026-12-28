"""What the account endpoints receive and return."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
)

# Addresses of the site, and names that could pass for the team.
RESERVED_HANDLES = frozenset(
    {"admin", "administrator", "api", "atlas", "culinary", "me", "moderator", "root", "support"}
)
MIN_DIFFERENT_CHARACTERS = 5


def _refuse_reserved(handle: str) -> str:
    if handle in RESERVED_HANDLES:
        raise ValueError("this name is reserved")
    return handle


def _refuse_repetition(password: str) -> str:
    if len(set(password)) < MIN_DIFFERENT_CHARACTERS:
        raise ValueError("this password is too easy to guess")
    return password


Email = Annotated[EmailStr, AfterValidator(str.lower), Field(max_length=254)]
Token = Annotated[str, Field(min_length=1, max_length=128)]
# Six digits of the phone, or a recovery code.
Code = Annotated[str, StringConstraints(strip_whitespace=True, max_length=40)]
NewPassword = Annotated[
    str, Field(min_length=12, max_length=128), AfterValidator(_refuse_repetition)
]
Handle = Annotated[
    str,
    StringConstraints(to_lower=True, pattern=r"^[A-Za-z0-9][A-Za-z0-9_]{1,29}$"),
    AfterValidator(_refuse_reserved),
]
DisplayName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Biography = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class _Input(BaseModel):
    """Unknown fields are refused, so nobody can believe that they were taken."""

    model_config = ConfigDict(extra="forbid")


class Registration(_Input):
    """Registration form."""

    invitation: Token
    email: Email
    password: NewPassword
    handle: Handle
    display_name: DisplayName


class Credentials(_Input):
    """Sign-in form. The limits of a new password do not apply to an existing one."""

    email: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, max_length=254)]
    password: Annotated[str, Field(min_length=1, max_length=128)]
    code: Code = Field(default="", description="Needed when the second factor is on.")


class CurrentPassword(_Input):
    """Proof that the person is still the one who signed in."""

    password: Annotated[str, Field(min_length=1, max_length=128)]
    code: Code = Field(default="", description="Needed when the second factor is on.")


class EmailRequest(_Input):
    """Ask for an email."""

    email: Email


class LinkToken(_Input):
    """The token of a verification link."""

    token: Token


class PasswordReset(_Input):
    """The token of a recovery link, with the new password."""

    token: Token
    password: NewPassword


class ProfileUpdate(_Input):
    """Fields of the own profile. Those left out do not change."""

    display_name: DisplayName = ""
    biography: Biography = ""


class PublicProfile(BaseModel):
    """What everyone can see."""

    model_config = ConfigDict(from_attributes=True)

    handle: str
    display_name: str
    biography: str


class Me(PublicProfile):
    """What a person sees of the own account."""

    email: str
    role: Literal["member", "administrator"]
    second_factor: bool
    needs_second_factor: bool = Field(
        description="This administrator can do nothing more than a member until it is on."
    )


class SessionState(BaseModel):
    """Who is signed in, and the token that every change must carry."""

    user: Me | None
    csrf_token: str | None


class InvitationSummary(BaseModel):
    """An invitation, without its link."""

    id: UUID
    created_at: datetime
    expires_at: datetime
    used_by: str | None


class InvitationList(BaseModel):
    """The latest invitations."""

    items: list[InvitationSummary]


class NewInvitation(BaseModel):
    """The link, shown once."""

    link: str
