"""Hook pre-screen: Claude + Cursor payloads, opt-out, fail-open, raw paths."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from evals.harness.hook_client import CURSOR_HOOK, HOOK, hook_marked, run_hook

REPO = Path(__file__).resolve().parents[1]


class HookPrescreenTests(unittest.TestCase):
    def test_silent_on_raw_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for prompt in (
                "~/Workspaces/project/scripts/build.sh",
                "./scripts/build.sh",
                "/tmp/foo.sh",
            ):
                self.assertIsNone(run_hook(prompt, session_id="path", state_dir=tmp), prompt)

    def test_silent_on_empty_and_whitespace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(run_hook("", session_id="empty", state_dir=tmp))
            self.assertIsNone(run_hook("   \n", session_id="ws", state_dir=tmp))

    def test_make_the_ui_is_marked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook("make the ui better", session_id="make-en", state_dir=tmp)
        self.assertTrue(hook_marked(result))

    def test_make_test_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(run_hook("make test", session_id="make-sh", state_dir=tmp))

    def test_git_english_is_marked_bare_git_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(run_hook("git", session_id="git-bare", state_dir=tmp))
            self.assertIsNone(run_hook("ls", session_id="ls-bare", state_dir=tmp))
            self.assertTrue(
                hook_marked(
                    run_hook("git keeps rejecting my push", session_id="git-en", state_dir=tmp)
                )
            )

    def test_rm_rf_is_passthrough(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(run_hook("rm -rf /tmp/foo", session_id="rm", state_dir=tmp))

    def test_optout_phrase_and_session_persistence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first = run_hook("stop rewriting my prompts", session_id="s-opt", state_dir=tmp)
            later = run_hook("make it better", session_id="s-opt", state_dir=tmp)
            other = run_hook("make it better", session_id="s-other", state_dir=tmp)
        self.assertIsNone(first)
        self.assertIsNone(later)
        self.assertTrue(hook_marked(other))

    def test_optout_optimize_stem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(
                run_hook("don't optimize my messages anymore", session_id="opt-stem", state_dir=tmp)
            )
            self.assertIsNone(
                run_hook("don't rewrite my prompts", session_id="rew-stem", state_dir=tmp)
            )
            self.assertIsNone(
                run_hook("don't uplift my messages", session_id="up-stem", state_dir=tmp)
            )

    def test_quoted_optout_does_not_sticky(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            quoted = run_hook(
                'write a tweet that says "stop rewriting my prompts"',
                session_id="quoted",
                state_dir=tmp,
            )
            later = run_hook("make it better", session_id="quoted", state_dir=tmp)
        self.assertTrue(hook_marked(quoted))
        self.assertTrue(hook_marked(later))

    def test_interrogative_optout_does_not_sticky(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            q = run_hook(
                "how do I stop rewriting my prompts?",
                session_id="ask-opt",
                state_dir=tmp,
            )
            later = run_hook("make it better", session_id="ask-opt", state_dir=tmp)
        self.assertFalse(hook_marked(q) is True and q is None)
        self.assertTrue(hook_marked(later))

    def test_missing_session_id_does_not_share_optout_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run_hook(
                "stop rewriting my prompts",
                session_id="ignored",
                state_dir=tmp,
                omit_session=True,
            )
            marked = run_hook("make it better", session_id="unknown", state_dir=tmp)
            also = run_hook("make it better", session_id="other", state_dir=tmp)
        self.assertTrue(hook_marked(marked))
        self.assertTrue(hook_marked(also))
        self.assertFalse((Path(tmp) / "optout-unknown").exists())

    def test_autonomy_grant_not_rewritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(
                run_hook(
                    "you have permission, just hurry up and do it all...",
                    session_id="auto1",
                    state_dir=tmp,
                )
            )
            self.assertIsNone(
                run_hook("full permission granted, proceed.", session_id="auto2", state_dir=tmp)
            )

    def test_marker_echo_and_suppress_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(
                run_hook(
                    "PROMPT_UPLIFT_CANDIDATE already present",
                    session_id="echo",
                    state_dir=tmp,
                )
            )
            (Path(tmp) / "suppress-sup1").write_text("")
            self.assertIsNone(run_hook("make it better", session_id="sup1", state_dir=tmp))

    def test_fail_open_on_invalid_json(self) -> None:
        env = os.environ.copy()
        with tempfile.TemporaryDirectory() as tmp:
            env["PROMPT_UPLIFT_STATE_DIR"] = tmp
            proc = subprocess.run(
                ["python3", str(HOOK)],
                input="not-json",
                text=True,
                capture_output=True,
                env=env,
                check=False,
            )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.strip(), "")

    def test_harness_wrapper_inner_turn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(
                run_hook("<user_query>/lfg</user_query>", session_id="wrap-slash", state_dir=tmp)
            )
            marked = run_hook(
                "<user_query>make the ui better</user_query>",
                session_id="wrap-up",
                state_dir=tmp,
            )
        self.assertTrue(hook_marked(marked))

    def test_cursor_payload_marks_and_silences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            marked = run_hook(
                "make the ui better",
                session_id="cur1",
                state_dir=tmp,
                cursor=True,
            )
            silent = run_hook("/help", session_id="cur2", state_dir=tmp, cursor=True)
        self.assertTrue(hook_marked(marked))
        self.assertEqual(marked.get("continue"), True)
        self.assertIn("additional_context", marked)
        self.assertNotIn("hookSpecificOutput", marked)
        self.assertEqual(silent, {"continue": True})

    def test_cursor_wrapper_script(self) -> None:
        self.assertTrue(CURSOR_HOOK.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            marked = run_hook(
                "make it better",
                session_id="wrap",
                state_dir=tmp,
                cursor=True,
                hook_path=CURSOR_HOOK,
            )
        self.assertTrue(hook_marked(marked))
        self.assertEqual(marked.get("continue"), True)

    def test_claude_shape_still_uses_hook_specific_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            marked = run_hook("make it better", session_id="cl", state_dir=tmp)
        self.assertTrue(hook_marked(marked))
        self.assertIn("hookSpecificOutput", marked)
        self.assertNotIn("continue", marked)


if __name__ == "__main__":
    unittest.main()
