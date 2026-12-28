import unittest

from runtime.workspace import (
    Artifact, AuthorizationError, Bookshelf, Composition, Journal,
    Notebook, Toolbox, Workbench, WorkspaceError,
)


class WorkspaceRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.bookshelf = Bookshelf()
        self.toolbox = Toolbox()
        self.workbench = Workbench(self.bookshelf, self.toolbox)

    def test_notebook_organizes_composition_and_journal(self):
        notebook = Notebook("Research notebook")
        composition = Composition("Specification", "draft")
        journal = Journal("Research log")
        notebook.organize(composition)
        notebook.organize(journal)
        self.assertEqual(notebook.artifact_ids, (composition.id, journal.id))

    def test_notebook_rejects_unrelated_artifact(self):
        notebook = Notebook("Notebook")
        with self.assertRaises(TypeError):
            notebook.organize(Artifact("Generic"))

    def test_bookshelf_persists_and_workbench_opens(self):
        notebook = Notebook("Notebook")
        self.bookshelf.save(notebook)
        opened = self.workbench.open(notebook.id)
        self.assertIs(opened, notebook)
        self.assertEqual(self.workbench.active_artifact_id, notebook.id)

    def test_workbench_does_not_imply_persistence(self):
        notebook = Notebook("Unsaved")
        with self.assertRaises(WorkspaceError):
            self.workbench.open(notebook.id)
        self.assertFalse(self.bookshelf.contains(notebook.id))

    def test_composition_revisions_are_explicit_and_numbered(self):
        composition = Composition("Draft", "one")
        second = composition.revise("two", actor="owner")
        self.assertEqual(second["revision"], 2)
        self.assertEqual(composition.body, "two")
        revisions = composition.revisions
        revisions[0]["body"] = "tampered"
        self.assertEqual(composition.revisions[0]["body"], "one")

    def test_journal_is_append_only_through_public_api(self):
        journal = Journal("Log")
        first = journal.append("Started review", actor="owner")
        second = journal.append("Completed review", actor="owner")
        self.assertEqual(first["sequence"], 1)
        self.assertEqual(second["sequence"], 2)
        entries = journal.entries
        entries[0]["text"] = "tampered"
        self.assertEqual(journal.entries[0]["text"], "Started review")

    def test_toolbox_requires_authorization(self):
        self.toolbox.register(
            "echo",
            lambda context, args: {"context": context, "value": args["value"]},
            lambda context, args: context.get("allow") is True,
        )
        with self.assertRaises(AuthorizationError):
            self.workbench.invoke_tool("echo", {"allow": False}, {"value": "x"})
        result = self.workbench.invoke_tool(
            "echo", {"allow": True}, {"value": "verified"}
        )
        self.assertEqual(result["value"], "verified")

    def test_toolbox_rejects_duplicate_capability(self):
        handler = lambda context, args: None
        authorize = lambda context, args: True
        self.toolbox.register("sample", handler, authorize)
        with self.assertRaises(WorkspaceError):
            self.toolbox.register("sample", handler, authorize)

    def test_toolbox_rejects_unknown_capability(self):
        with self.assertRaises(WorkspaceError):
            self.workbench.invoke_tool("missing", {}, {})


if __name__ == "__main__":
    unittest.main()
