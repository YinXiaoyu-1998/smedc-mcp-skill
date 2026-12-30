import re
import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "smedc-mcp"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def section(document: str, heading: str) -> str:
    marker = f"## {heading}\n"
    if marker not in document:
        raise AssertionError(f"Missing active section: {heading}")
    return document.split(marker, 1)[1].split("\n## ", 1)[0]


def launcher_versions(content: str) -> list[str]:
    # Explicit install references only; bare minimum/history versions are not pins.
    patterns = (
        r"""smedc-mcp-launcher@([^\s`"']+)""",
        r"""launcher[\\/]+versions[\\/]+([^\\/\s`"']+)""",
        r'''"launcherVersion"\s*:\s*"([^"]+)"''',
        r"this document pins launcher\s+(\S+?)(?=[.;]?(?:\s|$))",
    )
    return [
        match.group(1)
        for pattern in patterns
        for match in re.finditer(pattern, content)
    ]


class SmedcSkillContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill_text = read(SKILL_ROOT / "SKILL.md")
        cls.openai_yaml = read(SKILL_ROOT / "agents" / "openai.yaml")
        cls.update_guide = read(SKILL_ROOT / "references" / "update-skill.md")
        cls.readme_text = read(ROOT / "README.md")
        cls.readme_zh_text = read(ROOT / "README.zh.md")
        cls.current_text = "\n".join(
            [
                cls.skill_text,
                cls.openai_yaml,
                cls.update_guide,
                cls.readme_text,
                cls.readme_zh_text,
            ]
        )

    def test_discovery_names_both_brands_with_the_stable_skill_id(self) -> None:
        metadata = self.skill_text.split("---", 2)[1]
        self.assertIn("name: smedc-mcp\n", metadata)
        self.assertIn('display_name: "企业智脑-MCP"', self.openai_yaml)
        self.assertIn("企业智脑（SMEDC）", metadata)
        self.assertIn("$smedc-mcp", self.openai_yaml)

    def test_general_upgrade_routes_all_installed_official_companions(self) -> None:
        upgrade = read(SKILL_ROOT / "references" / "upgrade-cleanup.md")
        self.assertIn("给我升级一下 SMEDC", self.skill_text)
        scope = "all official companion skills already installed on this computer"
        self.assertIn(scope, " ".join(self.skill_text.split()))
        self.assertIn(scope, upgrade)
        self.assertIn("#refresh-installed-companions-during-a-general-upgrade", upgrade)

    def test_current_smedc_contract_is_documented(self) -> None:
        expected_terms = [
            "smedc-mcp",
            "SMEDC_BASE_URL",
            "smedc",
            "smedc_login",
            "smedc_logout",
            "smedc_auth_status",
            "smedc_get_current_user",
            "smedc_list_org_skills",
            "smedc_upload_org_skill",
            "smedc_download_org_skill",
            "smedc_remove_org_skill",
            "smedc-business-analysis",
            "smedc-delivery-ledger",
            "YinXiaoyu-1998/smedc-companion-skills",
            "YinXiaoyu-1998/smedc-mcp-skill",
        ]

        for term in expected_terms:
            with self.subTest(term=term):
                self.assertIn(term, self.current_text)

    def test_published_cost_card_workflow_is_directory_and_local_csv_only(self) -> None:
        self.assertIn("references/cost-cards.md", self.skill_text)
        guide = read(SKILL_ROOT / "references" / "cost-cards.md")
        for contract in ["matching service rollout", "35", "38",
                         "query_structured_dataset", "download_cost_cards", "costCardIds",
                         "sourceDocumentId", "jobRef", "revision", "finally",
                         "matched_product_name", "24 hours", "100", "32 KiB"]:
            with self.subTest(contract=contract):
                self.assertIn(contract, guide)
        self.assertIn("Filter by exact `store_name`", guide)
        self.assertIn("store-aware launcher and matching", guide)
        self.assertIn("not an upload template", guide)
        self.assertIn("entire batch", guide)
        self.assertIn("Explicit IDs", guide)
        self.assertIn("same name", guide)
        for field in ["cost_card_id", "enterprise_name", "source_namespace", "spu_id", "sku_id", "store_name",
                      "dish_name", "specification_name", "base_category_name", "sale_price",
                      "has_cost_card", "source_dish_deleted", "revision", "source_document_id",
                      "import_batch_id", "item_row_count", "recipe_count", "byte_size", "csv_schema_version"]:
            self.assertIn(f"`{field}`", guide)
        self.assertIn("archiving an original leaves active card", guide)
        self.assertIn("old successful idempotency key does not restore", guide)
        self.assertIn("group-level", guide)
        self.assertIn("no default grants", guide)
        self.assertIn("safe asynchronous", guide)
        self.assertIn("Only an `applied` batch", " ".join(guide.split()))
        self.assertIn("importBatch.publicationSummary", guide)
        self.assertIn("readable `sourceSheetSummary` remains an array", guide)
        for invariant in ["metadataPolicy: \"none\"", "selection is flat", "retryable 409",
                          "open or refresh the fixed category list",
                          'query_jobs({query: {mode: "import_receipt", jobRef}})', "cost_card_<costCardId>.csv",
                          "archive_cost_card({costCardId})", "plus `fileName`", "Revoked access returns 404"]:
            self.assertIn(invariant, guide)

    def test_in_store_orders_require_release_and_current_authorization_with_parameter_safe_examples(self) -> None:
        self.assertIn("references/in-store-orders.md", self.skill_text)
        guide = read(SKILL_ROOT / "references" / "in-store-orders.md")
        for contract in ["matching", "no grants", "finally", "31 columns", "结账方式JSON"]:
            with self.subTest(contract=contract):
                self.assertIn(contract, guide)
        examples = [(name, json.loads(payload)) for name, payload in re.findall(
            r"`([a-z_]+)` —[^\n]*\n\n```json\n([\s\S]*?)\n```", guide)]
        self.assertEqual(7, len(examples))
        upload = examples[0][1]
        self.assertEqual("in_store_orders", upload["dataset"])
        self.assertEqual("path", upload["file"]["encoding"])
        self.assertNotIn("snapshotDate", upload)
        self.assertEqual(
            ("query_jobs", {"query": {"mode": "import_receipt", "jobRef": {
                "kind": "partition_import", "id": "pi_synthetic_example"
            }}}),
            examples[1],
        )
        bundle, status, resume = examples[-3:]
        self.assertEqual("bundle", bundle[1]["delivery"])
        self.assertEqual("range", bundle[1]["mode"])
        self.assertEqual(("download_structured_partitions", {"mode": "status", "requestId": "pd_synthetic_example"}), status)
        self.assertEqual(("download_structured_partitions", {"mode": "resume", "requestId": "pd_synthetic_example"}), resume)
        for state in ["待制作", "未结账", "已结账", "已撤单", "已退单"]:
            self.assertIn(state, guide)
        self.assertIn("Unknown source states and empty states", guide)
        self.assertIn("Request fingerprints are preserved", guide)
        self.assertIn("ZIP requests for the old name expire", guide)
        self.assertFalse((SKILL_ROOT / "references" / "settled-orders.md").exists())

    def test_every_active_launcher_reference_uses_the_exact_pin(self) -> None:
        pin, = re.findall(r"^  launcher-package: (smedc-mcp-launcher@\d+\.\d+\.\d+)$", self.skill_text, re.M)
        install = SKILL_ROOT / "scripts/launcher-install"
        version = pin.split("@")[1]
        package = json.loads(read(install / "package.json"))
        locked = json.loads(read(install / "package-lock.json"))["packages"]
        self.assertEqual(package["dependencies"], {"smedc-mcp-launcher": version})
        self.assertEqual(locked[""]["dependencies"], package["dependencies"])
        self.assertEqual(locked["node_modules/smedc-mcp-launcher"]["version"], version)
        for name, dependency in locked.items():
            if name:
                self.assertTrue(dependency["resolved"].startswith("https://registry.npmjs.org/"))
                self.assertRegex(dependency["integrity"], r"^sha512-")
        for guide in ["host-configuration", "dsh-compat", "upgrade-cleanup"]:
            body = read(SKILL_ROOT / f"references/{guide}.md")
            self.assertNotIn('args: ["serve"]', body)
            self.assertNotIn("node scripts/launcher-config.mjs", body)
            self.assertIn("Node", body)
            self.assertIn("serve", body)
        for document in (self.readme_text, self.readme_zh_text, self.skill_text.split("---", 2)[2]):
            self.assertFalse(launcher_versions(document), "Active installation docs should use the metadata pin")

    def test_lifecycle_tasks_link_to_real_sections(self) -> None:
        anchors = {heading.lower().replace(" ", "-")
                   for heading in re.findall(r"^## ([\w -]+)$", self.skill_text, re.M)}
        links = dict(re.findall(r"\[([^\]]+)\]\(#([\w-]+)\)", self.skill_text))
        for task in ("Install", "Sign in", "Configure host", "Remove or uninstall"):
            with self.subTest(task=task):
                self.assertIn(links.get(task), anchors)

    def test_install_guidance_uses_current_repository_and_skill_name(self) -> None:
        for document, install_heading, update_heading, launcher_heading in [
            (self.readme_text, "Install The Skill", "Update The Skill", "Official Launcher"),
            (self.readme_zh_text, "安装 Skill", "更新 Skill 本体", "正式 Launcher"),
        ]:
            with self.subTest(language=install_heading):
                install = section(document, install_heading)
                self.assertIn("YinXiaoyu-1998/smedc-mcp-skill", section(document, update_heading))
                self.assertIn("~/.agents/skills/smedc-mcp", install)
                self.assertIn("skills/smedc-mcp", install)
                self.assertIn(
                    "SMEDC_BASE_URL=https://api.smedatacenter.xyz",
                    section(document, launcher_heading),
                )

    def test_published_archive_reference_matches_install_pins(self) -> None:
        for path in sorted(SKILL_ROOT.rglob("*")):
            if path.suffix in {".md", ".yaml"}:
                with self.subTest(path=path.relative_to(SKILL_ROOT)):
                    body = read(path).split("---", 2)[2] if path.name == "SKILL.md" else read(path)
                    self.assertFalse(set(launcher_versions(body)) - {"..."}, path)
        reference = read(SKILL_ROOT / "references" / "ledger-pdf-tools.md")
        self.assertNotIn("once published", reference)
        self.assertIn("service archive delivery", reference)
        self.assertIn("references/ledger-pdf-tools.md", self.skill_text)

    def test_partition_bundle_flow_is_release_gated_and_parameter_safe(self) -> None:
        self.assertIn("references/partition-downloads.md", self.skill_text)
        downloads = read(SKILL_ROOT / "references" / "partition-downloads.md")
        range_guide = section(downloads, "Filtered Partition Range Downloads (Release Gated)")
        self.assertIn("`0.8.0`", range_guide)
        self.assertIn("`storeNameContains`", range_guide)
        guide = section(downloads, "Optional Partition Bundle Downloads (Release Gated)")
        for contract in [
            'mode: "range"', 'delivery: "bundle"', 'mode: "resume"', 'mode: "status"',
            "idempotencyKey", "retryAfterSeconds", "isError", "failed", "expired",
            "valid empty extract", "operator-only", "last consumer", "Range download is the default",
        ]:
            self.assertIn(contract, guide)

    def test_published_menu_contract_preserves_release_and_workflow_boundaries(self) -> None:
        refs = SKILL_ROOT / "references"
        menu = read(refs / "menu-analysis.md")
        workflow = read(refs / "enterprise-workflows.md").split(
            "### Menu sources (release gated)", 1)[1].split("### Weekly report", 1)[0]
        self.assertIn("references/menu-analysis.md", self.skill_text)
        self.assertIn("Launcher 0.33.0 已发布", menu)
        self.assertIn("trace.json", menu)
        self.assertNotIn("pin cannot run it", workflow)
        self.assertIn("launcher-package: smedc-mcp-launcher@0.40.0", self.skill_text)
        self.assertFalse(launcher_versions(menu + workflow))
        for term in ("0.32.0", "1.2.0", "1.1.0", "meituan-daily-ingestion", "menuVersion: 1",
                     "hqAccountRef", "weeklyUpdates", "weekStart", "executionDate", "refreshId",
                     "due", "failed", "pending", "confirmed", "workflowAction", "observed_zero"):
            self.assertIn(term, workflow)
        for dataset in ("item_sales", "coupon_redemptions", "store_dish_catalog", "dish_catalog", "cost_cards"):
            self.assertIn("smedc-download-meituan-" + dataset.replace("_", "-"), menu)
            self.assertIn(dataset, workflow)
        self.assertIn("store_cost_cards", workflow)
        for term in ("store_cost_cards", "all_store_cost_cards", "storeCard.unitCost", "item.exclusion", "coupon_redemptions_partial", "get_my_permissions", "list_structured_datasets",
                     "menuAnalysis.file", "schemaVersion: 2", "menu-relations.v2", "authorizationScope", "storeScope", "默认收起", "Agent 主动分析", "fingerprint",
                     "byteSize", "checksumSha256", "rowCount", "31 个门店日", "MENU_SOURCE_CHANGED",
                     "MENU_RANGE_LIMIT", "MENU_ACCESS_DENIED", "MENU_INTEGRITY_ERROR", "eventCoverage"):
            self.assertIn(term, menu)

    def test_menu_companions_resolve_from_the_core_skill_alone(self) -> None:
        ids = {"smedc-restaurant-pos-cleaning", "smedc-menu-profit-diagnosis-sop",
               "smedc-yishuai-jiujiang-design", "smedc-menu-sku-slimming", "smedc-menu-quarterly-refresh"}
        with tempfile.TemporaryDirectory() as folder:
            # The core installation has no repository READMEs or companion scripts.
            installed = Path(folder) / "smedc-mcp"
            shutil.copytree(SKILL_ROOT, installed)
            entry = read(installed / "SKILL.md")
            routing = section(entry, "Optional Companion Skills")
            path, anchor = re.search(
                r"\[menu companion guide\]\(([^#]+)#([^)]+)\)", routing
            ).groups()
            guide_path = (installed / path).resolve()
            self.assertTrue(guide_path.is_relative_to(installed.resolve()))
            local = section(read(guide_path), anchor)
            self.assertEqual(set(re.findall(r"^\| [^|]+ \| +`([a-z-]+)` +\|", local, re.M)), ids)
            for skill_id in ids:
                for document in (routing, self.readme_text, self.readme_zh_text):
                    with self.subTest(skill_id=skill_id):
                        self.assertIn(f"`{skill_id}`", document)
            self.assertIn("生成报告需要准备技能和用户选择的一个报告技能", local)
            self.assertIn("用户指定的 Excel 或 CSV 优先", local)
            self.assertIn("菜单分析", read(installed / "agents/openai.yaml"))
            for command in (
                "python3 scripts/prepare.py --config CONFIG.json --output NEW_DIR [--excel]",
                "python3 scripts/build_report.py --facts FACTS.json --output OUT.html [--answers ANSWERS.json]",
            ):
                self.assertIn(f"`{command}`", local)
                self.assertFalse((installed / command.split()[1]).exists())

    def test_menu_reuse_requires_live_access_and_separates_simulation(self) -> None:
        guide = read(SKILL_ROOT / "references/menu-analysis.md")
        local = section(guide, "本地菜单分析")
        refresh = local.split("### 换报告前复核", 1)[1]
        for condition in ("smedc_get_current_user", "get_my_permissions", "停止使用受影响的缓存",
                          "asOf", "fingerprint", "重新领取受影响的分区", "用户明确选择",
                          "store_dish_catalog", "store_cost_cards", "不带 `menuAnalysis`",
                          "simulation.date", "simulation.confirmed", "模拟不能证明历史实际毛利"):
            with self.subTest(condition=condition):
                self.assertIn(condition, refresh)
        self.assertIn("不用 `search_document_evidence`", local)
        self.assertIn("不写入长期记忆", local)
        self.assertFalse(launcher_versions(local))

    def test_menu_examples_bind_the_same_scope_and_use_only_direct_delivery(self) -> None:
        guide = read(SKILL_ROOT / "references/menu-analysis.md")
        examples = [(name, json.loads(raw)) for name, raw in re.findall(
            r"`(\w+)` —[^\n]*\n\n```json\n([\s\S]+?)\n```", guide)]
        self.assertEqual([name for name, _ in examples], [
            "describe_structured_dataset_coverage", "download_structured_partitions",
            "download_structured_partitions", "upload_structured_dataset",
            "upload_structured_dataset"])
        coverage, download, download_v3, upload, bulk = [example for _, example in examples]
        self.assertEqual(set(coverage), {"dataset", "enterpriseName", "storeNameContains"})
        self.assertEqual(set(download), set(coverage) | {"mode", "delivery", "startDate", "endDate", "menuAnalysis"})
        self.assertEqual(set(download_v3), set(coverage) | {"mode", "delivery", "startDate", "endDate", "menuAnalysis"})
        self.assertEqual({key: download[key] for key in coverage}, coverage)
        self.assertEqual({key: download_v3[key] for key in coverage}, coverage)
        self.assertEqual((download["dataset"], download["mode"], download["delivery"]),
                         ("item_sales", "range", "direct"))
        self.assertEqual((download_v3["dataset"], download_v3["mode"], download_v3["delivery"]),
                         ("item_sales", "range", "direct"))
        self.assertEqual(download["menuAnalysis"], {"version": 2, "asOf": "2026-12-18T06:00:00+08:00"})
        self.assertEqual(download_v3["menuAnalysis"], {"version": 3, "asOf": "2026-12-18T06:00:00+08:00"})
        self.assertEqual(set(upload), {"dataset", "enterpriseName", "startDate", "endDate",
                                       "idempotencyKey", "file", "menuSource"})
        for key in ("dataset", "enterpriseName", "startDate", "endDate"):
            self.assertEqual(upload[key], download[key])
        self.assertEqual(upload["startDate"], upload["endDate"])
        self.assertTrue(Path(upload["file"]["filePath"]).is_absolute())
        self.assertEqual(upload["file"]["encoding"], "path")
        self.assertEqual(upload["menuSource"], {
            "version": 1, "storeNames": coverage["storeNameContains"], "rowCount": 5,
            "observedAt": download["menuAnalysis"]["asOf"],
            "filters": "all_items_sales_and_returns_unsplit",
        })

        self.assertEqual(set(bulk), set(upload))
        self.assertEqual(bulk["menuSource"]["version"], 2)
        self.assertEqual(bulk["menuSource"]["filters"], upload["menuSource"]["filters"])
        stores = bulk["menuSource"]["storeNames"]
        self.assertEqual(len(set(stores)), len(stores))
        self.assertGreater(len(stores), 1)
        start, end = (date.fromisoformat(bulk[key]) for key in ("startDate", "endDate"))
        self.assertLess(end, date.fromisoformat(bulk["menuSource"]["observedAt"][:10]))
        days = (end - start).days + 1
        self.assertTrue(1 < days <= 31)
        self.assertLessEqual(days * len(stores), 10000)
        for term in ("Launcher 0.33.0 支持批量补采", "menuSourceVersion: 2", "MENU_SOURCE_CONFLICT", "仍只用 v1"):
            self.assertIn(term, guide)

    def test_archive_tool_table_exposes_only_frozen_public_inputs(self) -> None:
        reference = read(SKILL_ROOT / "references" / "ledger-pdf-tools.md")
        rows = ["| " + " | ".join(cell.strip() for cell in line.strip("|").split("|")) + " |"
                for line in reference.splitlines() if line.startswith("| `")]
        self.assertEqual(rows, [
            "| `describe_ledger_pdf_coverage` | date selection | `storeNames`, `cursor` |",
            '| `download_ledger_pdf_bundle` with `mode: "range"` | `delivery`, `storeNames`, date selection | `idempotencyKey` |',
            '| `download_ledger_pdf_bundle` with `mode: "status"` | `requestId` | none |',
            '| `download_ledger_pdf_bundle` with `mode: "resume"` | `requestId`, `delivery` | none |',
        ])

    def test_archive_local_download_is_the_default_and_unrestricted_after_extraction(self) -> None:
        reference = read(SKILL_ROOT / "references" / "ledger-pdf-tools.md")
        for text in [
            "download_ledger_pdf_bundle",
            "localDirectory",
            "checksumSha256",
            "ordinary",
            "no restriction on that",
            "LEDGER_PDF_BUNDLE_VERIFY_FAILED",
        ]:
            self.assertIn(text, reference)
        self.assertIn("give the employee the fresh", reference)
        self.assertIn("Do not fetch, proxy, cache, or", reference)
        self.assertIn("extract the ZIP from the link", reference)
        self.assertIn("download_ledger_pdf_bundle", self.skill_text)
        self.assertIn("ordinary deliverables", self.skill_text)

    def test_employee_archive_guidance_uses_scheduled_generation_only(self) -> None:
        reference = read(SKILL_ROOT / "references" / "ledger-pdf-tools.md")
        self.assertNotIn("refresh_ledger_pdfs", reference)
        self.assertIn("Employee agents cannot trigger", reference)
        self.assertIn("including admins", reference)
        self.assertIn("not PDF completion", self.skill_text)
        self.assertIn("cannot trigger generation through MCP or HTTP", self.skill_text)

    def test_store_review_examples_cover_platform_facts_and_omit_unread_text(self) -> None:
        guide = read(SKILL_ROOT / "references" / "store-reviews.md")
        examples = [(name, json.loads(payload)) for name, payload in re.findall(
            r"`(upsert_store_reviews|query_store_reviews)` —[^\n]*\n\n```json\n([\s\S]*?)\n```", guide)]
        self.assertEqual(11, len(examples))
        rows = [row for name, payload in examples if name == "upsert_store_reviews" for row in payload["reviews"]]
        self.assertEqual({"replied", "unreplied_no_content", "unreplied_with_content", "needs_verification"}, {row["replyStatus"] for row in rows if "replyStatus" in row})
        unknown = [row for row in rows if row.get("replyStatus") == "needs_verification"]
        self.assertTrue(unknown)
        self.assertNotIn("content", unknown[0])
        self.assertNotIn("merchantReply", unknown[0])
        self.assertEqual(["unreplied_no_content", "unreplied_with_content"], examples[-1][1]["replyStatuses"])
        self.assertFalse(examples[-1][1]["hasReply"])
        for row in rows:
            self.assertNotIn("draftReply", row)
            self.assertNotIn("aiSource", row)

    def test_published_feedback_examples_keep_same_minute_records_distinct(self) -> None:
        guide = read(SKILL_ROOT / "references" / "store-reviews.md")
        examples = [(name, json.loads(payload)) for name, payload in re.findall(
            r"`(upsert_store_reviews|query_store_reviews)` —[^\n]*\n\n```json\n([\s\S]*?)\n```", guide)]
        rows = [row for name, payload in examples if name == "upsert_store_reviews" for row in payload["reviews"] if "feedbackId" in row]
        self.assertEqual(["feedback-test-a", "feedback-test-b"], [row["feedbackId"] for row in rows])
        self.assertEqual(rows[0]["reviewerName"], rows[1]["reviewerName"])
        self.assertEqual(rows[0]["reviewedAt"], rows[1]["reviewedAt"])
        queries = [payload for name, payload in examples if name == "query_store_reviews" and "feedbackId" in payload]
        self.assertEqual("feedback-test-a", queries[0]["feedbackId"])

    def test_attendance_labor_discovery_is_bilingual_and_service_gated(self) -> None:
        metadata = self.skill_text.split("---", 2)[1]
        for term in ("乐才", "人效", "labor efficiency", "attendance", "smedc-download-lecai-attendance"):
            with self.subTest(term=term):
                self.assertIn(term, metadata)
        for term in ("考勤", "人效", "labor efficiency"):
            self.assertIn(term, self.openai_yaml)
        self.assertIn("launcher-package: smedc-mcp-launcher@0.40.0", metadata)
        self.assertNotIn("0.40.0 is a candidate", self.skill_text)
        for term in ("0.40.0", "This Skill installs", "matching service", "native host tool discovery"):
            self.assertIn(term, self.skill_text)
        for document, term in ((self.readme_text, "labor efficiency"), (self.readme_zh_text, "人效")):
            self.assertIn("references/workforce.md", document)
            self.assertIn("smedc-download-lecai-attendance", document)
            self.assertIn(term, document)
            self.assertIn("employee-directory.md#incomplete-records-and-identity-issues", document)

    def test_lecai_daily_source_is_optional_windowed_and_workflow_bound(self) -> None:
        guide = read(SKILL_ROOT / "references" / "enterprise-workflows.md")
        flat = " ".join(guide.split())
        for term in (
            "launcher 0.40.0 or later", "Check the active installation",
            "matching service capability", "native tool discovery",
            "Workflow package 1.4.0", "later compatible package",
            "`meituan-daily-ingestion`", "optional `lecai`", "empty `stores` list",
            "companyRef", "accountRef", "storeName", "fromDay", "untilDay",
            "{path, departmentId}", "only the authorized SMEDC dish catalog",
            "exact slash-delimited parent store nodes", "include descendants",
            "lecaiDiscovery", "operatorName", "orgCodes", "读取乐才门店", "lecaiAware",
            "operation.expectedVersion", "attendanceCounts", "original file",
            "snapshot.window", "snapshot.lecaiWindow", "window.endDate", "minus 6 days",
            "Only a scheduled run", "backfills", "resumed run",
            "kind: \"attendance\"", "sourceHash",
            "canonical normalized JSON file bytes", "trailing newline",
            "workflowAction", "import_external_attendance", "group of linked stores",
            "complete days", "gap", "homeStoreId", "non-overlapping",
            "smedc-download-lecai-attendance", "get_workflow_status", "auto-confirms",
        ):
            with self.subTest(term=term):
                self.assertIn(term, flat)

    def test_labor_efficiency_contract_and_permission_intersection_are_documented(self) -> None:
        guide = read(SKILL_ROOT / "references" / "workforce.md")
        requests = [json.loads(raw)["request"] for raw in re.findall(
            r"```json\n([\s\S]*?)\n```", guide)]
        by_action = {payload["action"]: payload for payload in requests}
        labor_requests = [payload for payload in requests if payload["action"] == "labor_efficiency"]
        legacy = [payload for payload in labor_requests if "version" not in payload]
        self.assertEqual(len(legacy), 1)
        labor = legacy[0]
        self.assertEqual(set(labor), {
            "action", "enterpriseKey", "storeIds", "startDate", "endDate",
            "grain", "byDepartment", "departmentIds",
        })
        self.assertEqual(labor["enterpriseKey"], "demo-enterprise")
        self.assertEqual(labor["grain"], "half_hour")
        self.assertTrue(labor["byDepartment"])
        for term in ("day", "half_hour", "hour", "meal", "lecai", "native",
                     "complete", "partial", "unavailable"):
            self.assertIn(f"`{term}`", guide)
        for field in (
            "storeId", "day", "departmentId", "departmentName", "bucket", "source",
            "sales", "orders", "people", "seconds", "plannedSeconds", "unassignedSeconds",
            "unlocatedSeconds", "unassignedSales", "salesPerHour", "ordersPerHour",
            "salesPerPerson", "ordersPerPerson", "coverage", "warnings", "version", "unknownPeople",
        ):
            with self.subTest(field=field):
                self.assertIn(f"`{field}`", guide)
        for phrase in ("intersection", "管理员身份不隐含数据读取权", "原生本人打卡隔离",
                       "合成数据", "零分母", "不把 `lecai` 与 `native` 相加"):
            self.assertIn(phrase, guide)

        imported = by_action["import_external_attendance"]
        self.assertEqual(set(imported), {"action", "enterpriseKey", "workflowAction", "file"})
        self.assertEqual(set(imported["workflowAction"]), {
            "workflowId", "runId", "actionId", "installationId",
            "assignmentEpoch", "controlVersion",
        })
        self.assertEqual(set(imported["file"]), {"encoding", "path"})
        self.assertEqual(imported["file"]["encoding"], "path")
        self.assertTrue(imported["file"]["path"].startswith("/synthetic/"))
        for phrase in ("record_workflow_action", "不含结尾换行", "receiptId", "created",
                       "linked", "pending", "changed", "rows", "zeroConfirmed", "16 MiB"):
            self.assertIn(phrase, guide)

    def test_labor_efficiency_v2_and_contributions_are_discovery_gated_and_permission_paginated(self) -> None:
        guide = read(SKILL_ROOT / "references" / "workforce.md")
        requests = [json.loads(raw)["request"] for raw in re.findall(
            r"```json\n([\s\S]*?)\n```", guide)]
        labor_v2 = [payload for payload in requests
                    if payload["action"] == "labor_efficiency" and payload.get("version") == 2]
        self.assertEqual(len(labor_v2), 1)
        versioned = labor_v2[0]
        self.assertEqual(set(versioned), {
            "action", "version", "enterpriseKey", "storeIds", "startDate", "endDate",
            "grain", "byDepartment", "departmentIds",
        })
        contributions = [payload for payload in requests
                         if payload["action"] == "labor_contributions"]
        self.assertEqual(len(contributions), 2)
        page, extended = contributions
        self.assertTrue(page["byDepartment"])
        self.assertEqual(extended, {**page, "includeAttributionEvidence": True})
        for term in ("0.42.0+", "includeAttributionEvidence", "attributionEvidence"):
            self.assertIn(term, guide)
            self.assertIn(term, self.skill_text)
        for term in ("relationState", "orderState", "sourceIdentityRef", "candidateRefs",
                     "policyVersion", "name_difference", "revoked", "suppressed", "不写回"):
            self.assertIn(term, guide)
        self.assertEqual(set(page), {
            "action", "enterpriseKey", "storeIds", "startDate", "endDate",
            "grain", "byDepartment", "departmentIds", "resultRef", "metricRef",
        })
        self.assertNotIn("version", page)
        self.assertRegex(page["resultRef"], r"^[a-f0-9]{64}$")
        self.assertRegex(page["metricRef"], r"^[a-f0-9]{64}$")
        for key in ("enterpriseKey", "storeIds", "startDate", "endDate",
                    "grain", "byDepartment", "departmentIds"):
            self.assertEqual(page[key], versioned[key])
        for term in ("0.41.0+", "matching service", "native host tool discovery", "匹配的服务能力",
                     "宿主原生工具发现", "旧请求", "resultRef", "metricRef", "labor_contributions",
                     "按权分页", "汇总读权与明细读权分开", "终止在可读汇总", "翻页前撤权",
                     "重新鉴权", "不把分页小计相加", "31 日", "93 店日", "500 行",
                     "未舍入", "默认折叠", "「事实缺口」抽屉"):
            with self.subTest(term=term):
                self.assertIn(term, guide)
        for term in ("0.40.0", "0.41.0+", "version: 2", "labor_contributions", "resultRef",
                     "metricRef", "native host tool discovery", "默认折叠", "事实缺口"):
            with self.subTest(skill_term=term):
                self.assertIn(term, self.skill_text)
        for term in ("includeRecipeRefs", "menuEvidence", "rateBases.sales", "rateBases.orders"):
            self.assertIn(term,guide)
        self.assertNotIn("菜品销售的部门归属只认企业智脑菜品库", guide)
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        for term in ("覆盖率都只读", "不创建候选记录", "新会话重新取证", "剔除已生效"):
            self.assertIn(term, menu)
        self.assertNotIn("0.41.0 已发布", guide)
        self.assertNotIn("0.41.0 已发布", self.skill_text)

    def test_nearest_available_menu_and_cost_selection_freezes_as_of(self) -> None:
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        dish = read(SKILL_ROOT / "references" / "dish-catalog.md")
        cost = read(SKILL_ROOT / "references" / "cost-cards.md")
        for term in (
            "0.41.0+", "匹配服务部署", "宿主原生工具发现", "保留 0.40.0 安装 pin",
            "最近可用日", "每条销售按实际销售门店和营业日分别选择菜品身份与成本",
            "前后双向查找", "距离相同选较早一天", "同日多次观测取 `asOf` 之前最后一次成功观测",
            "菜品先穷尽同企业同正式门店全部可读快照", "同店穷尽后才查", "集团历史与当前",
            "企业通用卡", "不把他店专用卡给本店", "取数时点冻结",
            "只纳入截止时刻前已经存在且成功的观测/发布/导入", "不虚构今天或建档日",
            "单位配方成本 = 含税合计成本 ÷ 加工份数", "同一张卡多行原料只计一次",
        ):
            with self.subTest(menu_term=term):
                self.assertIn(term, menu)
        for term in ("0.41.0+", "current-state", "same-store", "equal distance",
                     "earlier date", "frozen `asOf`", "headquarters current and history"):
            with self.subTest(dish_term=term):
                self.assertIn(term, dish)
        for term in ("0.41.0+", "current-state", "same-store", "equal distance",
                     "earlier date", "frozen `asOf`", "group history and current",
                     "Never another store's dedicated card", "enterprise-general"):
            with self.subTest(cost_term=term):
                self.assertIn(term, cost)

    def test_menu_v3_line_references_takeaway_dual_numbers_and_independent_attribution(self) -> None:
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        skill = self.skill_text
        for term in (
            "menuAnalysis.version=3", "schemaVersion: 3", "menu-relations.v3",
            "逐行引用", "每份来源在清单只登记一次", "篡改行号", "跨店引用", "过期清单",
            "外卖订单号和收银订单号", "外卖订单号唯一命中时优先", "只算一次", "不选第一行",
            "一条销售只归属一次", "同店同平台商品及规格确认可复用",
            "不自动写入服务端或后台候选表", "仅用于本期本地复算和解释",
            "预览不写入", "调用 `confirm` 写入",
            "query_sales_attributions", "manage_sales_attributions",
            "顶层严格对象为 `{enterpriseKey, view, ...}`",
            "`{request:{action:\"preview\"或\"confirm\",enterpriseKey,changes,...}}`",
            "previewRef", "expectedVersions", "requestId", "attributionChangeSchema",
            "subject", "operation", "slot", "target", "effectiveFrom", "effectiveTo",
            "reason", "expectedVersion", "conversion", "excluded", "numerator", "denominator",
            "店内销售", "美团外卖", "京东秒送", "淘宝闪购", "from <= to",
            "旧菜品库兼容字段仍显示原值不代表独立关系仍有效",
            "已撤销的关系不得从旧读路径复活", "撤权后重新查询只读取当前允许内容",
            "管理员管理权也不隐含业务读取权",
        ):
            with self.subTest(term=term):
                self.assertIn(term, menu)
        for term in ("0.41.0+", "smedc-mcp-launcher@0.40.0", "query_sales_attributions",
                     "manage_sales_attributions", "preview", "confirm", "matching service",
                     "native host tool discovery", "per-line", "frozen `asOf`"):
            with self.subTest(skill_term=term):
                self.assertIn(term, skill)
        for reference in ("combo-sales", "dish-catalog", "cost-cards"):
            guide = read(SKILL_ROOT / "references" / f"{reference}.md")
            for term in ("0.41.0+", "query_sales_attributions", "manage_sales_attributions",
                         "preview", "confirm", "schema"):
                with self.subTest(reference=reference, term=term):
                    self.assertIn(term, guide)

    def test_attribution_confirmation_and_revocation_boundaries_preserve_private_management_boundary(self) -> None:
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        combo = read(SKILL_ROOT / "references" / "combo-sales.md")
        dish = read(SKILL_ROOT / "references" / "dish-catalog.md")
        cost = read(SKILL_ROOT / "references" / "cost-cards.md")
        for term in ("预览不写入", "重复提交返回同一回执", "只处理明确勾选对象",
                     "保留审计", "Agent 主动查证相似菜名仅限本期", "不按金额多数强行归属",
                     "不复制整笔销售到多个部门"):
            with self.subTest(menu_term=term):
                self.assertIn(term, menu)
        self.assertIn("combo_sales", combo)
        self.assertIn("现有 `query_combo_sale_mappings`", combo)
        self.assertIn("不把它们扩成外卖或全商品归属接口", combo)
        self.assertIn("`combo_sales` 语义、来源、门店和权限范围不变", combo)
        for term in ("independent", "legacy `department_name`", "Admin management does not grant read access"):
            with self.subTest(dish_term=term):
                self.assertIn(term, dish)
        for term in ("current-state", "independent category grants", "admin", "does not grant read access"):
            with self.subTest(cost_term=term):
                self.assertIn(term, " ".join(cost.split()))

    def test_reports_drill_down_without_repeating_numbers_or_disclaimers(self) -> None:
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        workforce = read(SKILL_ROOT / "references" / "workforce.md")
        for document in (menu, workforce):
            for term in ("不逐行复述", "模板化免责声明", "默认折叠", "「事实缺口」抽屉",
                         "整份", "只在", "逐层", "未舍入", "越权"):
                with self.subTest(term=term):
                    self.assertIn(term, document)
        self.assertIn("不逐行复述", menu)
        self.assertIn("默认收起", menu)
        for term in ("Do not restate numbers", "template disclaimers", "default-collapsed",
                     "事实缺口", "layer by layer", "drilldown"):
            with self.subTest(skill_term=term):
                self.assertIn(term, self.skill_text)

    def test_sales_attribution_contract_examples_match_discovery_schema(self) -> None:
        menu = read(SKILL_ROOT / "references" / "menu-analysis.md")
        blocks = [json.loads(raw) for raw in re.findall(r"```json\n([\s\S]*?)\n```", menu)]
        queries = [block for block in blocks if "view" in block and "request" not in block]
        self.assertEqual(len(queries), 1)
        query = queries[0]
        self.assertEqual(query["enterpriseKey"], "demo-enterprise")
        self.assertEqual(query["view"], "takeaway")
        self.assertEqual(set(query), {
            "enterpriseKey", "view", "storeIds", "from", "to", "search", "limit", "includeDetails",
        })
        self.assertTrue(1 <= len(query["storeIds"]) <= 31)
        self.assertTrue(1 <= query["limit"] <= 100)
        self.assertLessEqual(query["from"], query["to"])
        self.assertLessEqual(len(query["search"]), 255)
        self.assertNotIn("cursor", query)

        manages = [block["request"] for block in blocks
                   if "request" in block and block["request"].get("action") in {"preview", "confirm"}]
        self.assertIs(query["includeDetails"], True)
        self.assertEqual(len(manages), 10)
        examples = {}
        for a,b in zip(manages[::2], manages[1::2]):
            self.assertEqual((a["action"],b["action"]), ("preview","confirm"))
            self.assertEqual({k:v for k,v in a.items() if k != "action"},
                             {k:v for k,v in b.items() if k in a and k!="action"})
            self.assertNotIn("effectiveFrom", a)
            self.assertNotIn("effectiveTo", a)
            change, = a["changes"]
            self.assertEqual(b["expectedVersions"],[change["expectedVersion"]])
            examples[change["reason"]] = change
        monthly, permanent, stop, undo, mapped = examples.values()
        self.assertEqual((monthly["effectiveFrom"],monthly["effectiveTo"]),("2026-12-01","2026-12-31"))
        self.assertNotIn("effectiveFrom",permanent)
        self.assertNotIn("effectiveTo",permanent)
        self.assertEqual((stop["operation"],stop["effectiveFrom"]),("end","2026-12-15"))
        self.assertEqual(undo["operation"],"revoke")
        self.assertEqual(undo["sourcePeriod"],dict(version=2,effectiveFrom=monthly["effectiveFrom"],
                                                     effectiveTo=monthly["effectiveTo"]))
        self.assertEqual(mapped["slot"],"sku")
        self.assertRegex(mapped["targetVersion"],r"^[0-9a-f]{64}$")
        self.assertNotIn("targetVersion",mapped["target"])
        self.assertNotIn("改期在顶层",menu)
        preview = next(block for block in manages if block["action"] == "preview")
        confirm = next(block for block in manages if block["action"] == "confirm")
        self.assertEqual(set(preview), {"action", "enterpriseKey", "changes","storeIds","from","to"})
        self.assertEqual(set(confirm), {
            "action", "enterpriseKey", "previewRef", "expectedVersions", "requestId", "changes","storeIds","from","to",
        })
        self.assertEqual(preview["enterpriseKey"], confirm["enterpriseKey"])
        self.assertEqual(preview["changes"], confirm["changes"])
        for field in ("storeIds","from","to"):
            self.assertEqual(preview[field], confirm[field])
            self.assertEqual(preview[field], query[field])
        self.assertTrue(1 <= len(preview["changes"]) <= 100)
        self.assertTrue(1 <= len(confirm["expectedVersions"]) <= 100)
        self.assertRegex(confirm["requestId"], r"^[0-9a-f-]{36}$")
        self.assertTrue(1 <= len(confirm["previewRef"]) <= 128)
        change = preview["changes"][0]
        self.assertEqual(set(change), {
            "subject", "operation", "slot", "target", "reason", "expectedVersion", "sourceVersion", "effectiveFrom", "effectiveTo",
        })
        self.assertRegex(change["sourceVersion"], r"^[a-f0-9]{64}$")
        self.assertEqual(change["subject"]["kind"], "takeaway")
        self.assertEqual(change["subject"]["source"], "meituan")
        self.assertIn(change["subject"]["channel"], {"美团外卖", "京东秒送", "淘宝闪购"})
        self.assertEqual(change["operation"], "set")
        self.assertEqual(change["slot"], "department")
        self.assertEqual(change["target"]["kind"], "department")
        self.assertTrue(change["reason"].strip())
        self.assertGreaterEqual(change["expectedVersion"], 0)
        self.assertEqual(confirm["expectedVersions"], [change["expectedVersion"]])
        for term in ("view", "pending", "products", "kitchens", "takeaway", "history",
                     "receipt", "skus", "expectedVersion", "previewRef", "expectedVersions",
                     "requestId", "storeIds", "search", "limit", "cursor"):
            with self.subTest(term=term):
                self.assertIn(term, menu)

    def test_employee_completion_and_identity_issue_contract_is_documented(self) -> None:
        guide = read(SKILL_ROOT / "references" / "employee-directory.md")
        flat = " ".join(guide.split())
        for term in (
            "includeIncomplete", "incompleteOnly", "get_employee", "update_employee",
            "departmentId", "departmentName", "thirdPartyEmployeeIds", "incomplete",
            "list_identity_issues", "resolve_identity", "expectedVersion",
            "reason: \"linked\"", "employeeUid: null", "create a pending employee",
            "login-account binding", "WeCom pairing", "native self-service punch",
            "correction approvals", "general directory editing authority",
            "The current Skill pin alone does not establish availability", "synthetic",
        ):
            with self.subTest(term=term):
                self.assertIn(term, flat)
        self.assertIn("## Incomplete records and identity issues", guide)

    def test_distributed_skill_has_no_retired_product_or_tenant_names(self) -> None:
        retired = re.compile(
            r"enterprise[- _]?hub|enterpricehub|maijia|麦家", re.IGNORECASE
        )
        for path in sorted(SKILL_ROOT.rglob("*")):
            if path.suffix not in {".md", ".yaml"}:
                continue
            with self.subTest(path=path.relative_to(SKILL_ROOT)):
                self.assertIsNone(retired.search(read(path)))


if __name__ == "__main__":
    unittest.main()
