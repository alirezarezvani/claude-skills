"""Run with python3 -m unittest scripts/test_api_response_headers.py."""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / "engineering/skills/api-design-reviewer/scripts/breaking_change_detector.py"
LOCATION = {"required": True, "schema": {"type": "string", "format": "uri-reference"}}


def contract(headers):
    accepted = {"description": "Poll the job at Location", "headers": headers}
    return {
        "openapi": "3.1.0",
        "info": {"title": "Reports", "version": "1"},
        "paths": {"/invoices": {"post": {"responses": {"202": accepted}}}},
    }


class ResponseHeaderTests(unittest.TestCase):
    def compare(self, before, after, expected_exit):
        with tempfile.TemporaryDirectory() as folder:
            old, new = Path(folder) / "old.json", Path(folder) / "new.json"
            old.write_text(json.dumps(before), encoding="utf-8")
            new.write_text(json.dumps(after), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(TOOL), str(old), str(new), "--format", "json", "--exit-on-breaking"],
                capture_output=True, text=True, timeout=10,
            )
        self.assertEqual(result.returncode, expected_exit, result.stderr or result.stdout)
        return json.loads(result.stdout)["changes"]

    def test_accepted_job_loses_its_polling_url(self):
        old = contract({"Location": LOCATION})
        for headers in ({}, {"Location": {"schema": {"type": "string"}}}):
            with self.subTest(headers=headers):
                change, = self.compare(old, contract(headers), 1)
                self.assertEqual(change["changeType"], "breaking")
                self.assertEqual(change["path"], "/paths/invoices/post/responses/202/headers/Location")

    def test_lost_submit_needs_a_polling_url_on_the_confirmation_too(self):
        before = contract({"Location": LOCATION})
        confirm = "/invoices/requests/confirm"
        before["paths"][confirm] = {"post": {"responses": {
            "200": {"description": "Request found", "headers": {"Location": LOCATION}},
        }}}
        after = copy.deepcopy(before)
        del after["paths"][confirm]["post"]["responses"]["200"]["headers"]
        change, = self.compare(before, after, 1)
        self.assertEqual(change["path"], f"/paths{confirm}/post/responses/200/headers/Location")

    def test_header_names_ignore_case_and_optional_headers_can_disappear(self):
        old = contract({"Location": LOCATION, "Retry-After": {"schema": {"type": "string"}}})
        self.assertEqual(self.compare(old, contract({"location": LOCATION}), 0), [])

    def test_content_type_is_handled_by_the_media_type_map(self):
        old = contract({"Content-Type": {"required": True, "schema": {"type": "string"}}})
        self.assertEqual(self.compare(old, contract({}), 0), [])

    def test_local_components_are_read_from_the_corresponding_version(self):
        def version(required):
            spec = contract({})
            responses = spec["paths"]["/invoices"]["post"]["responses"]
            accepted = responses["202"]
            accepted["headers"]["Location"] = {"$ref": "#/components/headers/StatusURL"}
            responses["202"] = {"$ref": "#/components/responses/Accepted"}
            spec["components"] = {
                "responses": {"Accepted": accepted},
                "headers": {"StatusURL": {**LOCATION, "required": required}},
            }
            return spec

        change, = self.compare(version(True), version(False), 1)
        self.assertTrue(change["path"].endswith("/headers/Location"))

    def test_unknown_references_do_not_imply_a_removed_header(self):
        new = contract({"Location": {"$ref": "#/components/headers/Loop"}})
        new["components"] = {"headers": {"Loop": {"$ref": "#/components/headers/Loop"}}}
        self.assertEqual(self.compare(contract({"Location": LOCATION}), new, 0), [])


if __name__ == "__main__":
    unittest.main()
