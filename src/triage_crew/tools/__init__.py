"""The service's own (server-side) tools. Each module is one concern; every tool is wrapped in
`safe_tool` where its Bot is built, never here, so tools stay plain functions that are easy to test.
"""
