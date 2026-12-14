# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Regressions for cleaning up failed substrate materialization."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from harness2.substrate.codex import CodexSubstrate


class SubstrateMaterialiseTests(unittest.TestCase):
    def test_codex_removes_staging_directory_when_copy_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tree_dir = root / "harness"
            tree_dir.mkdir()
            (tree_dir / "AGENTS.md").write_text("instructions\n", encoding="utf-8")
            staged = root / "staging"
            staged.mkdir()

            with (
                patch("harness2.substrate.codex.tempfile.mkdtemp", return_value=str(staged)),
                patch(
                    "harness2.substrate.codex.shutil.copy2",
                    side_effect=OSError("simulated copy failure"),
                ),
            ):
                with self.assertRaisesRegex(OSError, "simulated copy failure"):
                    CodexSubstrate().materialise(
                        tree_dir, SimpleNamespace(install_mode="codex_root"), {}
                    )

            self.assertFalse(staged.exists())
