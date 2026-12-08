import json
import re
from pathlib import Path
from translation_common import read_jar_bundles, read_custom_bundles

ROOT = Path(__file__).resolve().parent.parent

ACCOUNT_JAR = ROOT / "keycloak-account-ui.jar"
ACCOUNT_PREFIX = "theme/keycloak.v3/account/messages/"

BASE_JAR = ROOT / "keycloak-themes.jar"
BASE_PREFIX = "theme/base/account/messages/"

ACTIVE_FEATURES = {
    "applications",
    "device-activity",
    "personal-info",
    "shared",
    "signing-in",
    "navigation",
    "credential-metadata",
    "user-profile-metadata",
    "user-profile-validation",
}

PATTERNS = (
    re.compile(r"""\bt\(\s*["']([^"']+)["']"""),
    re.compile(r"""\bi18nKey\s*=\s*["']([^"']+)["']"""),
    re.compile(r"""\baddError\(\s*["']([^"']+)["']"""),
)

SOURCE_DIRS = (
    "js/apps/account-ui/src",
    "js/libs/ui-shared/src/user-profile",
)

def extract_keys(path):
    text = path.read_text(encoding="utf-8")

    return {
        key
        for pattern in PATTERNS
        for key in pattern.findall(text)
    }

def classify_feature(path):
    parts = path.parts

    if "ui-shared" in parts:
        return "shared"

    if "account-security" in parts:
        if path.stem == "SigningIn":
            return "signing-in"
        if path.stem == "DeviceActivity":
            return "device-activity"
        if path.stem in (
            "AccountRow",
            "LinkedAccounts",
            "LinkedAccountsToolbar",
        ):
            return "linked-accounts"
        return "unclassified"

    feature = parts[parts.index("src") + 1]

    if feature in ("root", "components", "utils"):
        return "shared"

    return feature

def extract_navigation_keys(source):
    path = source / "js/apps/account-ui/public/content.json"
    content = json.loads(path.read_text(encoding="utf-8"))

    visibility = {
        "isLinkedAccountsEnabled": False,
        "isViewApplicationsEnabled": True,
        "isOid4VciEnabled": False,
        "isViewGroupsEnabled": False,
        "isViewOrganizationsEnabled": False,
        "isMyResourcesEnabled": False,
    }

    active = set()
    inactive = set()

    def visit(items, parent_visible=True):
        for item in items:
            flag = item.get("isVisible")
            visible = parent_visible and (
                flag is None or visibility[flag]
            )

            target = active if visible else inactive
            target.add(item["label"])

            visit(item.get("children", []), visible)

    visit(content)
    return active, inactive

def collect_inventory(source):
    inventory = {}

    for directory in SOURCE_DIRS:
        source_dir = source / directory

        if not source_dir.is_dir():
            raise ValueError(f"Directory not found: {source_dir}")

        for path in sorted(source_dir.rglob("*")):
            if path.suffix not in (".ts", ".tsx"):
                continue

            keys = extract_keys(path)

            if keys:
                inventory[path.relative_to(source)] = keys

    features = {}

    for path, keys in inventory.items():
        feature = classify_feature(path)
        features.setdefault(feature, set()).update(keys)

    nav_active, nav_inactive = extract_navigation_keys(source)

    features["navigation"] = nav_active
    features["navigation-inactive"] = nav_inactive

    features["credential-metadata"] = {
        "basic-authentication",
        "password-display-name",
        "password-help-text",
        "password",
    }

    features["user-profile-metadata"] = {
        "email",
        "firstName",
        "lastName",
        "europeanaRegistrationUsername",
        "europeanaUsernameHelp",
    }

    features["user-profile-validation"] = {
        "error-user-attribute-required",
        "error-invalid-length",
        "error-invalid-length-too-short",
        "error-invalid-length-too-long",
        "error-invalid-email",
        "error-non-ascii-local-part-email",
        "error-username-invalid-character",
        "error-person-name-invalid-character",
        "error-invalid-multivalued-size",
        "error-invalid-value",
        "usernameExistsMessage",
        "emailExistsMessage",
    }

    return inventory, features


def classify_keys(features):
    active_keys = set().union(
        *(keys for feature, keys in features.items()
          if feature in ACTIVE_FEATURES)
    )

    inactive_keys = set().union(
        *(keys for feature, keys in features.items()
          if feature not in ACTIVE_FEATURES)
    )

    inactive_only = inactive_keys - active_keys

    return active_keys, inactive_only


def load_account_bundles():
    v3 = read_jar_bundles(ACCOUNT_JAR, ACCOUNT_PREFIX)
    base = read_jar_bundles(BASE_JAR, BASE_PREFIX)
    custom = read_custom_bundles(ROOT / "theme-v2/account/messages")
    return base, v3, custom


def locale_coverage(active_keys, locale, base, v3, custom):
    native_keys = set(base.get(locale, {})) | set(v3.get(locale, {}))
    custom_keys = set(custom[locale])
    covered = active_keys & (native_keys | custom_keys)
    missing = active_keys - covered
    return native_keys, custom_keys, covered, missing
