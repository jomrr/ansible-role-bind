"""Resolve the platform-native file targets of BIND primary and secondary zones."""

from collections.abc import Callable

from jinja2 import Environment, pass_environment


class FilterModule:
    """Controller-side zone layout for jomrr.bind."""

    @staticmethod
    @pass_environment
    def resolve(
        env: Environment, zones: list[dict[str, object]], targets: dict[str, dict[str, str]]
    ) -> list[dict[str, object]]:
        """Enrich file-backed zones without mutating inventory or reordering zones."""
        resolved = []
        for zone in zones:
            if zone["type"] == "primary":
                dynamic = env.call_filter("ansible.builtin.bool", zone.get("dynamic", False))
                target = "dynamic" if dynamic else "static"
            elif zone["type"] == "secondary":
                target = "secondary"
            else:
                resolved.append(zone)
                continue
            path = f"{targets[target]['path']}/{zone['file']}"
            resolved.append({**zone, "target_class": target, "file_path": path})
        return resolved

    def filters(self) -> dict[str, Callable]:
        """Register the role filter with Ansible."""
        return {"bind_resolve_zone_targets": self.resolve}
