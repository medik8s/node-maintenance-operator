import subprocess
import unittest


class ReleaseImagesTest(unittest.TestCase):
    def image_values(self, *assignments):
        result = subprocess.run(
            [
                "make",
                "--no-print-directory",
                "--silent",
                "--eval",
                'print-release-images:;@printf "%s|%s|%s|%s\\n" "$(IMG)" "$(BUNDLE_IMG)" "$(CATALOG_IMG)" "$(BUNDLE_OPERATOR_IMG)"',
                "print-release-images",
                *assignments,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip().split("|")

    def test_release_tags_match_pinned_bundle(self):
        base = "quay.io/medik8s/node-maintenance-operator"
        self.assertEqual(
            self.image_values("VERSION=0.20.3"),
            [
                f"{base}:v0.20.3",
                f"{base}-bundle:v0.20.3",
                f"{base}-catalog:v0.20.3",
                f"{base}:v0.20.3",
            ],
        )

    def test_post_submit_keeps_latest_tags_and_bundle_defaults_to_version(self):
        base = "quay.io/medik8s/node-maintenance-operator"
        self.assertEqual(
            self.image_values(),
            [
                f"{base}:latest",
                f"{base}-bundle:latest",
                f"{base}-catalog:latest",
                f"{base}:v0.20.3",
            ],
        )

    def test_explicit_image_override_is_used_for_bundle(self):
        self.assertEqual(
            self.image_values(
                "VERSION=0.20.4",
                "IMG=example.org/custom/operator:v0.20.4",
            )[-1],
            "example.org/custom/operator:v0.20.4",
        )

    def nested_image(self, *assignments):
        result = subprocess.run(
            [
                "make",
                "--no-print-directory",
                "--silent",
                "--eval",
                "print-nested-image:;@$(MAKE) --no-print-directory --silent --eval 'print-image:;@printf \"%s\" \"$$(IMG)\"' print-image",
                "print-nested-image",
                *assignments,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    def test_nested_post_submit_keeps_latest(self):
        self.assertEqual(self.nested_image(), "quay.io/medik8s/node-maintenance-operator:latest")

    def test_nested_release_keeps_explicit_version(self):
        self.assertEqual(
            self.nested_image("VERSION=0.20.3"),
            "quay.io/medik8s/node-maintenance-operator:v0.20.3",
        )


if __name__ == "__main__":
    unittest.main()
