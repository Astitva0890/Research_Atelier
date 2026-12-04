"""Offline behavior tests for literature-review ranking and synthesis safeguards."""

import unittest
import threading
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

import agent
import main


def arxiv_record(title, abstract, entry_id, **metadata):
    return SimpleNamespace(
        title=title,
        summary=abstract,
        entry_id=entry_id,
        authors=metadata.get("authors", []),
        published=metadata.get("published"),
        pdf_url=metadata.get("pdf_url"),
        categories=metadata.get("categories", []),
    )


def run_with_mocks(
    records,
    model_text="",
    model_exception=None,
    model_responses=None,
    topic="retrieval augmented generation for large language models",
    github_items=None,
    capture_client=False,
):
    client = MagicMock()
    client.results.side_effect = lambda search: iter(records)
    github_response = MagicMock()
    github_response.status_code = 200
    github_response.json.return_value = {"items": github_items or []}
    model = MagicMock()
    model.invoke.return_value = SimpleNamespace(content=model_text)
    if model_exception is not None:
        model.invoke.side_effect = model_exception
    elif model_responses is not None:
        model.invoke.side_effect = [
            response if hasattr(response, "content") else SimpleNamespace(content=response)
            for response in model_responses
        ]
    with (
        patch("agent.arxiv.Client", return_value=client),
        patch("agent.requests.get", return_value=github_response),
        patch("agent.llm", model),
    ):
        result = agent.generate_literature_review(topic)
    if capture_client:
        return result, model.invoke, client
    return result, model.invoke


class PaperRankingTests(unittest.TestCase):
    def test_relevant_interdisciplinary_candidate_ranks_above_off_topic_record(self):
        interdisciplinary = {
            "title": "Retrieval-augmented generation for biomedical language models",
            "abstract": "We study retrieval and generation for clinical question answering.",
        }
        off_topic = {
            "title": "Vision transformers for satellite image segmentation",
            "abstract": "This paper studies remote sensing image classification.",
        }

        ranked = agent.rank_papers(
            "retrieval augmented generation for large language models",
            [off_topic, interdisciplinary],
        )

        self.assertIs(ranked[0], interdisciplinary)
        self.assertIs(ranked[1], off_topic)  # low score ranks last; it is not hard-filtered

    def test_comparison_ranking_requires_both_methods_and_prioritizes_comparative_evidence(self):
        topic = "RAG versus fine-tuning for large language models"
        fine_tuning_only = {
            "title": "Fine-tuning large language models for instruction following",
            "abstract": "We study fine-tuning approaches for language models.",
        }
        rag_only = {
            "title": "Retrieval-augmented generation for question answering",
            "abstract": "We evaluate retrieval-augmented generation systems.",
        }
        survey = {
            "title": "A survey of trade-offs between RAG and fine-tuning for LLMs",
            "abstract": "This survey reviews both methods and their trade-offs.",
        }
        direct = {
            "title": "RAG versus fine-tuning for large language models: an empirical comparison",
            "abstract": "We compare both approaches on the same language-model tasks.",
        }

        ranked = agent.rank_papers(topic, [fine_tuning_only, rag_only, survey, direct])

        self.assertEqual(ranked, [direct, survey])

    def test_whole_topic_coverage_outranks_an_isolated_survey_signal(self):
        topic = "RAG versus fine-tuning for large language models"
        whole_topic_match = {
            "title": "RAG and fine-tuning for large language models",
            "abstract": "We discuss both approaches for large language models.",
        }
        partial_survey = {
            "title": "A survey of trade-offs between RAG and fine-tuning for LLMs",
            "abstract": "This survey reviews both methods.",
        }

        ranked = agent.rank_papers(topic, [partial_survey, whole_topic_match])

        self.assertIs(ranked[0], whole_topic_match)

    def test_comparison_topic_builds_targeted_arxiv_queries(self):
        topic = "RAG versus fine-tuning for large language models"

        queries = agent.build_arxiv_queries(topic)

        self.assertEqual(len(queries), 3)
        self.assertEqual(queries[0], topic)
        self.assertIn('"retrieval-augmented generation"', queries[1])
        self.assertIn('"fine-tuning"', queries[1])
        self.assertIn("survey", queries[2])
        self.assertIn("empirical", queries[2])


class GitHubRepositoryRelevanceTests(unittest.TestCase):
    topic = "Applications of Large Language Models in Automated Scientific Research"

    def search(self, items, *, topic=None, status=200, failure=None):
        response = MagicMock(status_code=status)
        response.json.return_value = {"items": items}
        if failure:
            response.raise_for_status.side_effect = failure
        with patch("agent.requests.get", return_value=response) as request:
            repositories, error = agent._retrieve_github_repositories(topic or self.topic)
        return repositories, error, request

    @staticmethod
    def repository(name, description, stars):
        return {
            "full_name": name,
            "description": description,
            "html_url": f"https://github.com/{name}",
            "stargazers_count": stars,
            "language": "Python",
        }

    def test_query_uses_concepts_metadata_scope_and_best_match_defaults(self):
        repo = self.repository("lab/automated-science", "LLM tools for scientific discovery", 2)
        _, _, request = self.search([repo])

        params = request.call_args.kwargs["params"]
        self.assertEqual(params["q"], "llm automated scientific in:name,description")
        self.assertEqual(params["per_page"], agent.GITHUB_SEARCH_CANDIDATES)
        self.assertNotIn("sort", params)
        self.assertNotIn("applications", params["q"])
        self.assertNotIn("research", params["q"])
        self.assertEqual(request.call_count, 1)

    def test_strong_low_star_repository_outranks_high_star_weak_match(self):
        strong = self.repository(
            "lab/automated-science",
            "Large language models automate scientific discovery.",
            2,
        )
        weak_popular = self.repository(
            "popular/llm-science-links",
            "A broad bibliography mentioning large language models and scientific robotics.",
            50000,
        )

        repositories, error, _ = self.search([weak_popular, strong])

        self.assertIsNone(error)
        self.assertEqual(
            [repo["name"] for repo in repositories],
            [strong["full_name"], weak_popular["full_name"]],
        )

    def test_high_star_repository_matching_only_through_scattered_bibliography_is_filtered(self):
        description = (
            "A bibliography lists large language models. "
            + "Robotics and cognitive-history references from older archives. " * 3
            + "Automated tools appear in a separate list. "
            + "Governance and policy references span multiple historical contexts. "
            + "Science is discussed elsewhere."
        )
        irrelevant = self.repository("archive/other-sources", description, 90000)

        repositories, error, _ = self.search([irrelevant])

        self.assertIsNone(error)
        self.assertEqual(repositories, [])

    def test_noisy_keyword_stuffing_does_not_pass_without_a_local_concept_match(self):
        description = "LLM automated scientific"
        noisy = self.repository("misc/keyword-list", description, 1000)

        repositories, _, _ = self.search([noisy])

        self.assertEqual(repositories, [])

    def test_generic_filler_and_comma_separated_keywords_do_not_count_as_context(self):
        descriptions = (
            (self.topic, "automated scientific tools"),
            (self.topic, "automation, science, tools"),
            (self.topic, "LLM automated scientific resources"),
            ("AI safety research", "AI research projects"),
        )

        for index, (topic, description) in enumerate(descriptions):
            with self.subTest(description=description):
                repository = self.repository(f"misc/noise-{index}", description, 1000)
                repositories, _, _ = self.search([repository], topic=topic)
                self.assertEqual(repositories, [])

    def test_strong_repository_name_matches_survive_keyword_only_description(self):
        repository = self.repository("lab/llm-automated-science", "LLM automated scientific", 1)

        repositories, error, _ = self.search([repository])

        self.assertIsNone(error)
        self.assertEqual([repo["name"] for repo in repositories], [repository["full_name"]])

    def test_two_concept_description_only_match_needs_and_gets_contextual_bonus(self):
        repository = self.repository(
            "lab/workflow-platform",
            "Automation workflows in science support repeatable experiments.",
            3,
        )

        repositories, error, _ = self.search(
            [repository], topic="automated scientific research",
        )

        self.assertIsNone(error)
        self.assertEqual([repo["name"] for repo in repositories], [repository["full_name"]])

    def test_ai_safety_remains_a_compound_topic_and_bare_ai_does_not_search(self):
        safety_topic = "AI safety research"
        concepts = set(agent._github_terms(safety_topic))
        self.assertEqual(concepts, {"artificial_intelligence", "safety"})
        self.assertGreaterEqual(
            agent._github_relevance_score(
                concepts, "safety-framework", "Artificial intelligence safety systems assess risks."
            ),
            agent.GITHUB_RELEVANCE_THRESHOLD,
        )

        _, error, request = self.search([], topic="AI research applications")
        self.assertIsNone(error)
        request.assert_not_called()

        machine_learning_concepts = set(agent._github_terms("machine learning fairness research"))
        self.assertEqual(machine_learning_concepts, {"machine_learning", "fairness"})
        self.assertGreaterEqual(
            agent._github_relevance_score(
                machine_learning_concepts, "fairness-tool",
                "Machine learning fairness methods improve evaluation workflows.",
            ),
            agent.GITHUB_RELEVANCE_THRESHOLD,
        )
        _, error, request = self.search([], topic="machine learning research")
        self.assertIsNone(error)
        request.assert_not_called()

    def test_equivalent_automation_and_science_wording_uses_one_bounded_fallback_query(self):
        response_without_match = MagicMock(status_code=200)
        response_without_match.json.return_value = {"items": []}
        repository = self.repository(
            "lab/science-workflow",
            "Automation workflows in science support repeatable experiments.",
            4,
        )
        response_with_match = MagicMock(status_code=200)
        response_with_match.json.return_value = {"items": [repository]}
        with patch(
            "agent.requests.get",
            side_effect=[response_without_match, response_with_match],
        ) as request:
            results, error = agent._retrieve_github_repositories("automated scientific research")

        self.assertIsNone(error)
        self.assertEqual([repo["name"] for repo in results], [repository["full_name"]])
        self.assertEqual(request.call_count, 2)
        self.assertIn("automated scientific", request.call_args_list[0].kwargs["params"]["q"])
        self.assertIn("automation science", request.call_args_list[1].kwargs["params"]["q"])

    def test_automation_and_scientific_source_topic_uses_the_matching_primary_query(self):
        repository = self.repository(
            "lab/automated-science",
            "Automated scientific discovery workflows support experiments.",
            1,
        )
        results, error, request = self.search([repository], topic="automation in science")

        self.assertIsNone(error)
        self.assertEqual([repo["name"] for repo in results], [repository["full_name"]])
        self.assertEqual(request.call_count, 1)
        self.assertIn("automated scientific", request.call_args.kwargs["params"]["q"])

    def test_equivalent_ai_and_artificial_intelligence_terms_use_bounded_fallback(self):
        response_without_match = MagicMock(status_code=200)
        response_without_match.json.return_value = {"items": []}
        repository = self.repository(
            "lab/safety-systems",
            "Artificial intelligence safety systems assess deployment risks.",
            2,
        )
        response_with_match = MagicMock(status_code=200)
        response_with_match.json.return_value = {"items": [repository]}
        with patch(
            "agent.requests.get",
            side_effect=[response_without_match, response_with_match],
        ) as request:
            results, error = agent._retrieve_github_repositories("AI safety research")

        self.assertIsNone(error)
        self.assertEqual([repo["name"] for repo in results], [repository["full_name"]])
        self.assertEqual(request.call_count, 2)
        self.assertIn("ai safety", request.call_args_list[0].kwargs["params"]["q"])
        self.assertIn('"artificial intelligence" safety', request.call_args_list[1].kwargs["params"]["q"])

    def test_empty_repository_metadata_is_ignored(self):
        repositories, error, _ = self.search([
            {"full_name": None, "description": None, "stargazers_count": 999999},
        ])

        self.assertIsNone(error)
        self.assertEqual(repositories, [])

    def test_no_qualifying_repository_returns_empty_successfully(self):
        unrelated = self.repository("misc/robotics", "A robotics bibliography", 100)

        repositories, error, _ = self.search([unrelated])

        self.assertIsNone(error)
        self.assertEqual(repositories, [])

        record = arxiv_record("Scientific study", "An abstract about a relevant scientific study.", "https://arxiv.org/abs/1")
        valid_draft = (
            "## Cross-paper interpretation\n\nThe abstract reports a result [P1].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )
        review, _ = run_with_mocks(
            [record], model_text=valid_draft, topic=self.topic,
            github_items=[unrelated],
        )
        self.assertTrue(review["complete"])
        self.assertEqual(review["repositories"], [])

    def test_empty_search_results_and_api_errors_are_handled(self):
        empty, empty_error, request = self.search([])
        self.assertEqual(empty, [])
        self.assertIsNone(empty_error)
        self.assertTrue(request.called)

        failed, error, _ = self.search(
            [], status=500, failure=RuntimeError("GitHub unavailable")
        )
        self.assertEqual(failed, [])
        self.assertIn("GitHub search failed", error)


class ArxivReadTimeoutRetryTests(unittest.TestCase):
    topic = "retrieval augmented generation"

    def make_client(self, results):
        client = MagicMock()
        client.delay_seconds = 3.0
        client.results.side_effect = results
        return client

    def test_read_timeout_retries_once_after_arxiv_delay(self):
        paper = arxiv_record(
            "Retrieval augmented generation",
            "An abstract about retrieval augmented generation.",
            "https://arxiv.org/abs/retry",
        )
        client = self.make_client([
            agent.requests.exceptions.ReadTimeout("read timed out"),
            iter([paper]),
        ])
        with self.assertLogs("agent", level="INFO") as captured:
            with (
                patch("agent.arxiv.Client", return_value=client) as client_factory,
                patch("agent.time.sleep") as sleep,
            ):
                papers, error = agent._retrieve_arxiv_records(self.topic)

        self.assertEqual(len(papers), 1)
        self.assertIsNone(error)
        self.assertEqual(client.results.call_count, 2)
        sleep.assert_called_once_with(3.0)
        client_factory.assert_called_once_with(delay_seconds=3.0, num_retries=1)
        retry_log = next(line for line in captured.output if "arxiv_read_timeout_retry_scheduled" in line)
        self.assertIn("provider=arxiv query_index=1 attempt=2 retry_delay_seconds=3.0", retry_log)
        self.assertNotIn(self.topic, retry_log)

    def test_read_timeout_retry_exhaustion_returns_existing_failure(self):
        client = self.make_client([
            agent.requests.exceptions.ReadTimeout("first read timed out"),
            agent.requests.exceptions.ReadTimeout("retry read timed out"),
            iter(()),
        ])
        with (
            patch("agent.arxiv.Client", return_value=client),
            patch("agent.time.sleep") as sleep,
        ):
            papers, error = agent._retrieve_arxiv_records(self.topic)

        self.assertEqual(papers, [])
        self.assertIn("arXiv query 1 failed (ReadTimeout)", error)
        self.assertEqual(client.results.call_count, 2)
        sleep.assert_called_once_with(3.0)

    def test_http_429_does_not_trigger_an_additional_application_retry(self):
        client = self.make_client([agent.arxiv.HTTPError("https://export.arxiv.org/api/query", 1, 429)])
        with (
            patch("agent.arxiv.Client", return_value=client) as client_factory,
            patch("agent.time.sleep") as sleep,
        ):
            papers, error = agent._retrieve_arxiv_records(self.topic)

        self.assertEqual(papers, [])
        self.assertIn("HTTPError", error)
        self.assertEqual(client.results.call_count, 1)
        sleep.assert_not_called()
        client_factory.assert_called_once_with(delay_seconds=3.0, num_retries=1)

    def test_deadline_with_no_room_for_delay_and_connect_skips_retry(self):
        client = self.make_client([
            agent.requests.exceptions.ReadTimeout("read timed out"),
            iter(()),
        ])
        with (
            patch("agent.arxiv.Client", return_value=client),
            patch("agent.time.monotonic", return_value=3.0),
            patch("agent.time.sleep") as sleep,
        ):
            papers, error = agent._retrieve_arxiv_records(self.topic, deadline=10.0)

        self.assertEqual(papers, [])
        self.assertIn("ReadTimeout", error)
        self.assertEqual(client.results.call_count, 1)
        sleep.assert_not_called()


class LiteratureReviewTests(unittest.TestCase):
    def test_arxiv_and_github_retrieval_are_started_concurrently(self):
        both_started = threading.Barrier(2)
        paper = {
            "title": "Retrieval for language models",
            "abstract": "This abstract evaluates retrieval augmented generation.",
            "authors": [], "published": None, "categories": [],
            "url": "https://arxiv.org/abs/concurrent", "pdf_url": None,
        }
        draft = (
            "## Cross-paper interpretation\n\nThe abstract evaluates retrieval [P1].\n\n"
            "## Candidate research gaps\n\nA broader sample could be examined."
        )
        def arxiv_lookup(topic, deadline=None):
            both_started.wait(timeout=2)
            return [paper], None
        def github_lookup(topic, deadline=None):
            both_started.wait(timeout=2)
            return [], None

        model = MagicMock()
        model.invoke.return_value = SimpleNamespace(content=draft)
        with (
            patch("agent._retrieve_arxiv_records", side_effect=arxiv_lookup),
            patch("agent._retrieve_github_repositories", side_effect=github_lookup),
            patch("agent.llm", model),
        ):
            result = agent.generate_literature_review("retrieval for language models")

        self.assertEqual(len(result["papers"]), 1)
        self.assertEqual(result["repositories"], [])

    def test_partial_arxiv_results_survive_a_later_query_failure(self):
        topic = "RAG versus fine-tuning for large language models"
        direct = arxiv_record(
            "RAG and fine-tuning for large language models: an empirical comparison",
            "We evaluate retrieval augmented generation and fine-tuning on shared tasks.",
            "https://arxiv.org/abs/partial",
        )
        client = MagicMock()
        client.results.side_effect = [iter([direct]), RuntimeError("simulated arXiv outage"), iter([])]
        github_response = MagicMock(status_code=200)
        github_response.json.return_value = {"items": []}
        draft = (
            "## Cross-paper interpretation\n\nThe retrieved abstract evaluates both approaches [P1].\n\n"
            "## Candidate research gaps\n\nA broader sample could examine further conditions."
        )
        model = MagicMock()
        model.invoke.return_value = SimpleNamespace(content=draft)
        with (
            patch("agent.arxiv.Client", return_value=client),
            patch("agent.requests.get", return_value=github_response),
            patch("agent.llm", model),
        ):
            result = agent.generate_literature_review(topic)

        self.assertEqual(len(result["papers"]), 1)
        self.assertEqual(result["papers"][0]["url"], direct.entry_id)
        self.assertIn("arXiv query 2 failed", result["errors"]["arxiv"])
        self.assertIn("Model-generated interpretation", result["review"])

    def test_no_joint_method_papers_returns_limitation_without_calling_model(self):
        topic = "RAG versus fine-tuning for large language models"
        unrelated_to_comparison = arxiv_record(
            "Fine-tuning large language models for instruction following",
            "We study fine-tuning methods for language models.",
            "https://arxiv.org/abs/1",
        )

        result, model_call = run_with_mocks([unrelated_to_comparison], topic=topic)

        self.assertEqual(result["papers"], [])
        self.assertIn("mentions both RAG/retrieval-augmented generation and fine-tuning", result["review"])
        self.assertIn("one-sided papers", result["review"])
        model_call.assert_not_called()

    def test_targeted_retrieval_merges_and_deduplicates_comparison_papers(self):
        topic = "RAG versus fine-tuning for large language models"
        direct = arxiv_record(
            "RAG versus fine-tuning for large language models: an empirical comparison",
            "We compare both approaches on the same language-model tasks.",
            "https://arxiv.org/abs/direct",
        )
        single_method = arxiv_record(
            "Fine-tuning large language models for instruction following",
            "We study fine-tuning methods for language models.",
            "https://arxiv.org/abs/single",
        )
        valid_draft = (
            "## Cross-paper interpretation\n\nThe abstract describes a direct comparison [P1].\n\n"
            "## Candidate research gaps\n\nThe sample is too small to establish a field-wide gap."
        )

        result, model_call, client = run_with_mocks(
            [single_method, direct],
            model_text=valid_draft,
            topic=topic,
            capture_client=True,
        )

        self.assertEqual(client.results.call_count, 3)
        self.assertEqual([paper["url"] for paper in result["papers"]], ["https://arxiv.org/abs/direct"])
        self.assertEqual(result["papers"][0]["citation_id"], "P1")
        self.assertEqual(result["papers"][0]["url"], "https://arxiv.org/abs/direct")
        self.assertIsNone(result["errors"]["synthesis"])
        self.assertIn("Model-generated interpretation", result["review"])
        self.assertTrue(model_call.called)

    def test_github_section_is_only_in_dedicated_results_not_review_text(self):
        record = arxiv_record("Retrieval for language models", "Retrieval is evaluated.", "https://arxiv.org/abs/1")
        repositories = [{
            "full_name": "example/rag-demo",
            "description": "This repository implements retrieval augmented generation for large language models.",
            "html_url": "https://github.com/example/rag-demo",
            "stargazers_count": 7,
            "language": "Python",
        }]
        valid_draft = (
            "## Cross-paper interpretation\n\nThe abstract reports an evaluation [P1].\n\n"
            "## Candidate research gaps\n\nNo field-wide gap can be inferred."
        )

        result, _ = run_with_mocks([record], model_text=valid_draft, github_items=repositories)

        self.assertEqual(len(result["repositories"]), 1)
        self.assertEqual(result["repositories"][0]["name"], "example/rag-demo")
        self.assertNotIn("## Related GitHub repositories", result["review"])

        fallback, _ = run_with_mocks([record], model_text="Invalid synthesis", github_items=repositories)
        self.assertEqual(len(fallback["repositories"]), 1)
        self.assertNotIn("## Related GitHub repositories", fallback["review"])

    def test_qualified_always_phrase_triggers_one_retry_then_succeeds(self):
        record = arxiv_record(
            "Retrieval for language models",
            "We evaluate retrieval augmentation but do not measure hallucination outcomes or compare fine-tuning.",
            "https://arxiv.org/abs/1",
        )
        first_draft = (
            "## Cross-paper interpretation\n\nRAG does not always eliminate hallucinations [P1].\n\n"
            "## Candidate research gaps\n\nThe abstract leaves this outcome open."
        )
        revised_draft = (
            "## Cross-paper interpretation\n\nThe abstract does not report hallucination outcomes [P1].\n\n"
            "## Candidate research gaps\n\nA direct comparison with fine-tuning is not established by this record [P1]."
        )
        result, model_call = run_with_mocks([record], model_responses=[first_draft, revised_draft])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn("'always'", model_call.call_args_list[1].args[0])
        self.assertIsNone(result["errors"]["synthesis"])
        self.assertIn("Model-generated interpretation", result["review"])
        self.assertIn("does not report hallucination outcomes [P1]", result["review"])

    def test_valid_first_attempt_is_accepted_without_retry(self):
        record = arxiv_record("Evidence retrieval for language models", "The abstract reports retrieval evaluation.", "https://arxiv.org/abs/1")
        valid_draft = (
            "## Cross-paper interpretation\n\nThe abstract reports retrieval evaluation [P1].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )

        result, model_call = run_with_mocks([record], model_text=valid_draft)

        self.assertEqual(model_call.call_count, 1)
        self.assertIsNone(result["errors"]["synthesis"])
        self.assertIn("Model-generated interpretation", result["review"])

    def test_truncated_first_response_retries_and_accepts_complete_synthesis(self):
        record = arxiv_record("Evidence retrieval for language models", "The abstract reports retrieval evaluation.", "https://arxiv.org/abs/1")
        truncated = SimpleNamespace(
            content=(
                "## Cross-paper interpretation\n\nThe abstract reports retrieval evaluation [P1].\n\n"
                "## Candidate research gaps"
            ),
            response_metadata={"finish_reason": "length"},
        )
        valid_retry = SimpleNamespace(
            content=(
                "## Cross-paper interpretation\n\nThe abstract reports retrieval evaluation [P1].\n\n"
                "## Candidate research gaps\n\nA larger sample could be reviewed."
            ),
            response_metadata={"finish_reason": "stop"},
        )

        result, model_call = run_with_mocks([record], model_responses=[truncated, valid_retry])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn("truncated_response check", model_call.call_args_list[1].args[0])
        self.assertEqual(model_call.call_args_list[0].kwargs["max_completion_tokens"], agent.SYNTHESIS_MAX_OUTPUT_TOKENS)
        self.assertEqual(model_call.call_args_list[1].kwargs["max_completion_tokens"], agent.SYNTHESIS_RETRY_OUTPUT_TOKENS)
        self.assertIsNone(result["errors"]["synthesis"])
        self.assertIn("Model-generated interpretation", result["review"])

    def test_truncated_responses_on_both_attempts_use_evidence_fallback(self):
        abstract = "The abstract reports retrieval evaluation."
        record = arxiv_record("Evidence retrieval for language models", abstract, "https://arxiv.org/abs/1")
        truncated = SimpleNamespace(
            content="## Cross-paper interpretation\n\nPartial synthesis [P1].",
            response_metadata={"finish_reason": "length"},
        )

        result, model_call = run_with_mocks([record], model_responses=[truncated, truncated])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn("retry failed the truncated_response check", result["errors"]["synthesis"])
        self.assertFalse(result["complete"])
        self.assertIn(abstract, result["review"])
        self.assertNotIn("Model-generated interpretation", result["review"])

    def test_citation_validation_failure_retries_and_validates_the_retry(self):
        record = arxiv_record("Evidence retrieval for language models", "The abstract reports retrieval evaluation.", "https://arxiv.org/abs/1")
        invalid_first = (
            "## Cross-paper interpretation\n\nThe abstract reports evaluation [P9].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )
        valid_retry = (
            "  ### Cross-paper interpretation ###  \n\nThe abstract reports evaluation [P1] and [P1].\n\n"
            " # Candidate research gaps # \n\nA larger sample could be reviewed."
        )

        result, model_call = run_with_mocks([record], model_responses=[invalid_first, valid_retry])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn("failed the citations check", model_call.call_args_list[1].args[0])
        self.assertIn("only allowed citation IDs for this response are: [P1]", model_call.call_args_list[0].args[0])
        self.assertIn("repeated references are allowed", model_call.call_args_list[0].args[0])
        self.assertIn("## Cross-paper interpretation\n## Candidate research gaps", model_call.call_args_list[1].args[0])
        self.assertIsNone(result["errors"]["synthesis"])
        self.assertIn("The abstract reports evaluation [P1]", result["review"])

    def test_retry_with_valid_citation_but_missing_heading_still_falls_back(self):
        record = arxiv_record("Evidence retrieval for language models", "The abstract reports retrieval evaluation.", "https://arxiv.org/abs/1")
        invalid_first = (
            "## Cross-paper interpretation\n\nThe abstract reports evaluation [P9].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )
        missing_heading_retry = (
            "## Cross-paper interpretation\n\nThe abstract reports evaluation [P1].\n\n"
            "## Other observations\n\nA larger sample could be reviewed."
        )

        with self.assertLogs("agent", level="WARNING") as captured:
            result, model_call = run_with_mocks([record], model_responses=[invalid_first, missing_heading_retry])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn('"stage": "citations"', captured.output[0])
        self.assertIn('"stage": "sections"', captured.output[1])
        self.assertIn("missing required section headings: candidate research gaps", result["errors"]["synthesis"])
        self.assertIn("The abstract reports retrieval evaluation.", result["review"])
        self.assertNotIn("Model-generated interpretation", result["review"])

    def test_section_validation_accepts_heading_levels_and_whitespace_but_requires_content(self):
        formatted = (
            "   ### Cross-paper interpretation ###   \n\nAn interpretation.\n\n"
            " # Candidate research gaps # \n\nA candidate for further study."
        )
        empty = "## Cross-paper interpretation\n\n## Candidate research gaps\n\nOnly one section has content."

        self.assertTrue(agent._has_required_interpretation_sections(formatted))
        self.assertFalse(agent._has_required_interpretation_sections(empty))

    def test_retry_validation_failure_is_logged_and_uses_safe_fallback(self):
        abstract = "The abstract evaluates retrieval for language models."
        record = arxiv_record("Evidence retrieval for language models", abstract, "https://arxiv.org/abs/1")
        absolute_first = (
            "## Cross-paper interpretation\n\nRAG always eliminates hallucinations [P1].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )
        invalid_retry = (
            "## Cross-paper interpretation\n\nThe abstract reports evaluation [P9].\n\n"
            "## Candidate research gaps\n\nA larger sample could be reviewed."
        )

        with self.assertLogs("agent", level="WARNING") as captured:
            result, model_call = run_with_mocks([record], model_responses=[absolute_first, invalid_retry])

        self.assertEqual(model_call.call_count, 2)
        self.assertIn('"stage": "absolute_wording"', captured.output[0])
        self.assertIn('"attempt": 1', captured.output[0])
        self.assertIn('"stage": "citations"', captured.output[1])
        self.assertIn("Synthesis retry failed the citations check", result["errors"]["synthesis"])
        self.assertIn(abstract, result["review"])
        self.assertNotIn("Model-generated interpretation", result["review"])

    def test_zero_usable_papers_returns_message_without_calling_model(self):
        unusable_record = SimpleNamespace(title="   ", summary="   ")
        for records in ([], [unusable_record]):
            with self.subTest(record_count=len(records)):
                result, model_call = run_with_mocks(records)

                self.assertEqual(result["papers"], [])
                self.assertIn("No usable arXiv papers", result["review"])
                self.assertIn("broader or reworded topic", result["review"])
                model_call.assert_not_called()

    def test_model_exception_returns_metadata_and_abstract_in_safe_fallback(self):
        abstract = "The paper studies retrieval for evidence-grounded question answering."
        record = arxiv_record("Evidence retrieval for language models", abstract, "https://arxiv.org/abs/1")
        result, model_call = run_with_mocks([record], model_exception=RuntimeError("model unavailable"))

        self.assertTrue(model_call.called)
        self.assertIn("RuntimeError", result["errors"]["synthesis"])
        self.assertNotIn("model unavailable", result["errors"]["synthesis"])
        self.assertEqual(result["papers"][0]["title"], "Evidence retrieval for language models")
        self.assertEqual(result["papers"][0]["abstract"], abstract)
        self.assertIn(abstract, result["review"])
        self.assertIn("No cross-paper interpretation is included", result["review"])
        self.assertNotIn("Model-generated interpretation", result["review"])

    def test_five_large_abstracts_produce_a_bounded_synthesis_request(self):
        records = [
            arxiv_record(
                f"Retrieval paper {index}",
                ("This study evaluates retrieval augmented generation for large language models. " * 5000),
                f"https://arxiv.org/abs/{index}",
            )
            for index in range(5)
        ]
        valid = (
            "## Cross-paper interpretation\n\nThe excerpts concern retrieval [P1].\n\n"
            "## Candidate research gaps\n\nA broader review could examine this question."
        )
        result, model_call = run_with_mocks(records, model_text=valid)

        prompt = model_call.call_args.args[0]
        self.assertEqual(len(result["papers"]), 5)
        self.assertLessEqual(len(prompt), agent.SYNTHESIS_MAX_INPUT_CHARS)
        self.assertLessEqual(
            agent._estimate_request_tokens(prompt, agent.SYNTHESIS_MAX_OUTPUT_TOKENS),
            agent.SYNTHESIS_MAX_ESTIMATED_REQUEST_TOKENS,
        )
        self.assertLessEqual(model_call.call_args.kwargs["max_completion_tokens"], agent.SYNTHESIS_MAX_OUTPUT_TOKENS)
        self.assertNotIn("Authors:", prompt)
        self.assertNotIn("URL:", prompt)
        self.assertLess(len(result["review"]), 12000)
        self.assertLessEqual(len(result["papers"][0]["abstract"]), agent.RETRIEVED_ABSTRACT_MAX_CHARS + 32)
        self.assertIn("[abstract shortened]", result["papers"][0]["abstract"])

    def test_bounded_abstract_excerpt_marks_only_shortened_text_with_budgeted_ellipsis(self):
        short_abstract = "A short abstract about retrieval."
        short_excerpt = agent._bounded_abstract_excerpt(short_abstract, "retrieval")
        self.assertEqual(short_excerpt, short_abstract)
        self.assertNotIn("…", short_excerpt)

        long_abstract = " ".join(
            f"Retrieval study {index} evaluates a relevant method and reports findings."
            for index in range(20)
        )
        excerpt = agent._bounded_abstract_excerpt(long_abstract, "retrieval")

        self.assertTrue(excerpt.endswith(" …"))
        self.assertNotIn("[excerpt limited]", excerpt)
        self.assertLessEqual(len(excerpt), agent.SYNTHESIS_ABSTRACT_CHARS)

    def test_bounded_retry_preserves_retry_instructions_and_reallocates_output_budget(self):
        base_prompt = "A" * agent.SYNTHESIS_MAX_INPUT_CHARS
        retry_note = "\n\nRevision required: retry instructions remain present."
        prompt = agent._bound_synthesis_prompt(
            base_prompt + retry_note,
            preserve_suffix=retry_note,
            completion_ceiling=agent.SYNTHESIS_RETRY_OUTPUT_TOKENS,
        )

        self.assertLessEqual(len(prompt), agent.SYNTHESIS_MAX_INPUT_CHARS)
        self.assertTrue(prompt.endswith(retry_note))
        self.assertLessEqual(
            agent._estimate_request_tokens(prompt, agent.SYNTHESIS_RETRY_OUTPUT_TOKENS),
            agent.SYNTHESIS_MAX_ESTIMATED_REQUEST_TOKENS,
        )

    def test_context_limit_error_returns_readable_evidence_fallback(self):
        abstract = "This paper evaluates retrieval for evidence-grounded question answering."
        records = [
            arxiv_record(f"Retrieval study {i}", abstract, f"https://arxiv.org/abs/{i}")
            for i in range(5)
        ]
        failure = RuntimeError(
            "Request too large for model openai/gpt-oss-20b on tokens per minute (TPM): "
            "Limit 8000, Requested 58283"
        )
        result, model_call = run_with_mocks(records, model_exception=failure)

        self.assertEqual(model_call.call_count, 1)
        self.assertIn("per-request token budget", result["errors"]["synthesis"])
        self.assertNotIn("58283", result["errors"]["synthesis"])
        self.assertIn("## Evidence reported in retrieved abstracts", result["review"])
        self.assertIn("Retrieval study 0", result["review"])
        self.assertIn(abstract, result["review"])
        self.assertIn("No cross-paper interpretation is included", result["review"])
        self.assertNotIn("Model-generated interpretation", result["review"])

    def test_model_rate_limit_is_reported_and_keeps_evidence_fallback(self):
        record = arxiv_record(
            "Retrieval study", "The abstract evaluates retrieval for question answering.",
            "https://arxiv.org/abs/rate-limit",
        )
        result, _ = run_with_mocks([record], model_exception=RuntimeError("Rate limit reached (429)"))

        self.assertIn("rate limit", result["errors"]["synthesis"])
        self.assertIn("Please retry later", result["errors"]["synthesis"])
        self.assertIn("## Retrieved evidence", result["review"])
        self.assertFalse(result["complete"])
        self.assertIn("The abstract evaluates retrieval", result["review"])

    def test_absolute_claim_with_valid_citation_uses_fallback(self):
        record = arxiv_record("RAG for language models", "An approach is described.", "https://arxiv.org/abs/1")
        text = (
            "## Cross-paper interpretation\n\nRAG always eliminates hallucinations [P1].\n\n"
            "## Candidate research gaps\n\nNo conclusion can be drawn."
        )
        result, _ = run_with_mocks([record], text)

        self.assertIn("absolute wording", result["errors"]["synthesis"])
        self.assertIn("'always'", result["errors"]["synthesis"])
        self.assertNotIn("RAG always eliminates hallucinations", result["review"])
        self.assertIn("An approach is described.", result["review"])

    def test_absolute_claim_without_citation_uses_fallback(self):
        record = arxiv_record("RAG for language models", "An approach is described.", "https://arxiv.org/abs/1")
        text = (
            "## Cross-paper interpretation\n\nRAG always eliminates hallucinations.\n\n"
            "## Candidate research gaps\n\nNo conclusion can be drawn."
        )
        result, _ = run_with_mocks([record], text)

        self.assertIn("absolute wording", result["errors"]["synthesis"])
        self.assertIn("'always'", result["errors"]["synthesis"])
        self.assertNotIn("RAG always eliminates hallucinations", result["review"])
        self.assertIn("An approach is described.", result["review"])

    def test_missing_optional_metadata_is_preserved_as_missing(self):
        record = SimpleNamespace(title="Retrieval in scientific discovery", summary=None)
        result, model_call = run_with_mocks(
            [record],
            "## Cross-paper interpretation\n\nNo comparison can be drawn from this record [P1].\n\n"
            "## Candidate research gaps\n\nA broader review is needed before proposing candidate gaps.",
        )

        self.assertEqual(set(result), {"topic", "papers", "repositories", "review", "errors", "complete"})
        self.assertEqual(len(result["papers"]), 1)
        paper = result["papers"][0]
        self.assertTrue({"title", "authors", "published", "abstract", "url", "pdf_url"}.issubset(paper))
        self.assertEqual(paper["citation_id"], "P1")
        self.assertEqual(paper["title"], "Retrieval in scientific discovery")
        self.assertEqual(paper["authors"], [])
        self.assertIsNone(paper["published"])
        self.assertEqual(paper["abstract"], "")
        self.assertIsNone(paper["url"])
        self.assertIsNone(paper["pdf_url"])
        self.assertEqual(paper["categories"], [])
        self.assertTrue(model_call.called)
        self.assertIn("Evidence reported in retrieved abstracts", result["review"])
        self.assertIn("Model-generated interpretation", result["review"])

    def test_unknown_model_citation_uses_safe_fallback(self):
        record = arxiv_record("RAG for language models", "An approach is described.", "https://arxiv.org/abs/1")
        result, _ = run_with_mocks([record], "The result is clear [P9].")

        self.assertIn("unknown", result["errors"]["synthesis"])
        self.assertNotIn("[P9]", result["review"])
        self.assertIn("[P1]", result["review"])

    def test_unsupported_broad_claim_is_rejected_without_invented_conclusions(self):
        record = arxiv_record("RAG for language models", "An approach is described.", "https://arxiv.org/abs/1")
        result, _ = run_with_mocks(
            [record],
            "## Cross-paper interpretation\n\nMost research uses this method [P1].\n\n"
            "## Candidate research gaps\n\nA possible gap needs further study.",
        )

        self.assertIn("broad generalization", result["errors"]["synthesis"])
        self.assertNotIn("Most research uses", result["review"])
        self.assertNotIn("A possible gap needs further study", result["review"])
        self.assertIn("An approach is described.", result["review"])
        self.assertIn("Candidate research gaps", result["review"])
        self.assertIn("five-or-fewer-record sample", result["review"])

    def test_citation_ids_must_be_unique_and_refer_to_returned_records(self):
        papers = [{"citation_id": "P1"}, {"citation_id": "P1"}]
        self.assertFalse(agent.validate_review_citations("Claim [P1].", papers))
        self.assertFalse(agent.validate_review_citations("Claim [P2].", [{"citation_id": "P1"}]))
        self.assertTrue(agent.validate_review_citations("Claim [P1].", [{"citation_id": "P1"}]))

    def test_generator_returns_at_most_five_records_with_unique_citation_ids(self):
        records = [
            arxiv_record(
                f"Retrieval augmented generation paper {i}", "Large language models use retrieval.",
                f"https://arxiv.org/abs/{i}", authors=[SimpleNamespace(name="A. Author")],
                published=datetime(2024, 1, 2), categories=["cs.CL"],
            )
            for i in range(7)
        ]
        result, _ = run_with_mocks(
            records,
            "## Cross-paper interpretation\n\nThe records discuss related questions [P1].\n\n"
            "## Candidate research gaps\n\nNo candidate gap can be established from abstracts alone.",
        )
        self.assertEqual(len(result["papers"]), 5)
        self.assertEqual([paper["citation_id"] for paper in result["papers"]], [f"P{i}" for i in range(1, 6)])


class LiteratureReviewFailureIntegrationTests(unittest.TestCase):
    def test_arxiv_timeout_preserves_github_results_and_sanitizes_partial_response(self):
        topic = "Retrieval augmented generation for large language models"
        arxiv_client = MagicMock()
        arxiv_client.delay_seconds = 3.0
        arxiv_client.results.side_effect = [
            agent.requests.exceptions.ReadTimeout("private provider timeout detail"),
            agent.requests.exceptions.ReadTimeout("private provider timeout detail"),
        ]
        repositories = [
            GitHubRepositoryRelevanceTests.repository(
                f"lab/retrieval-augmented-generation-{index}",
                "Retrieval augmented generation for large language models research implementation.",
                index,
            )
            for index in range(1, 6)
        ]
        github_response = MagicMock(status_code=200)
        github_response.json.return_value = {"items": repositories}
        client = TestClient(main.app)

        with (
            patch("agent.arxiv.Client", return_value=arxiv_client),
            patch("agent.requests.get", return_value=github_response),
            patch("agent.time.sleep"),
        ):
            response = client.post("/literature-review", json={"topic": topic})

        payload = response.json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(payload["papers"], [])
        self.assertEqual(len(payload["repositories"]), 5)
        self.assertCountEqual(
            [repo["name"] for repo in payload["repositories"]],
            [repo["full_name"] for repo in repositories],
        )
        self.assertEqual(payload["errors"], {
            "arxiv": "Some paper sources could not be retrieved.",
            "github": None,
            "synthesis": None,
        })
        self.assertFalse(payload["complete"])
        self.assertEqual(payload["message"], "We couldn't complete the literature review. Please try again.")
        self.assertEqual(
            payload["review"],
            "No papers could be retrieved. Please try again or broaden your topic.",
        )
        self.assertNotIn("ReadTimeout", response.text)
        self.assertNotIn("private provider timeout detail", response.text)
        self.assertEqual(arxiv_client.results.call_count, 2)


class ApiCompatibilityTests(unittest.TestCase):
    def test_chat_endpoint_hides_internal_agent_exception_details(self):
        client = TestClient(main.app)
        with patch("main.run_agent", side_effect=RuntimeError("INVALID_CHAT_HISTORY secret payload")):
            response = client.post("/ask", json={"question": "Explain vector database trade-offs"})

        self.assertEqual(response.status_code, 503)
        self.assertIn("Please retry", response.json()["detail"])
        self.assertNotIn("INVALID_CHAT_HISTORY", response.text)
        self.assertNotIn("secret payload", response.text)

    def test_review_route_returns_composed_review_without_caching_and_ask_is_preserved(self):
        topic = "RAG versus fine-tuning for large language models"
        composed_review = "## Cross-paper interpretation\n\nCurrent review [P1]."
        review_data = {
            "topic": topic,
            "papers": [{"citation_id": "P1", "title": "Example", "abstract": "Abstract", "url": "https://arxiv.org/abs/1"}],
            "repositories": [],
            "review": composed_review,
            "errors": {"arxiv": None, "github": None, "synthesis": None},
        }
        client = TestClient(main.app)
        homepage = client.get("/")
        self.assertEqual(homepage.headers["cache-control"], "no-store, max-age=0")
        self.assertIn("/static/app.js?v=7", homepage.text)
        self.assertIn("/static/research-paper-fan.js?v=2", homepage.text)
        self.assertIn("/static/review_markdown.js?v=2", homepage.text)

        with patch("main.generate_literature_review", return_value=review_data) as generate:
            response = client.post("/literature-review", json={"topic": topic})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["topic"], review_data["topic"])
        self.assertEqual(response.json()["papers"], review_data["papers"])
        self.assertEqual(response.json()["review"], review_data["review"])
        self.assertTrue(response.json()["complete"])
        self.assertIsNone(response.json()["message"])
        self.assertEqual(response.headers["cache-control"], "no-store, max-age=0")
        generate.assert_called_once_with(topic)

        with patch("main.run_agent", return_value={"answer": "Chat still works.", "steps": []}):
            chat_response = client.post("/ask", json={"question": "Explain retrieval augmented generation"})
        self.assertEqual(chat_response.status_code, 200)
        self.assertEqual(set(chat_response.json()), {"answer", "steps", "thread_id", "complete", "sources"})
        self.assertEqual(chat_response.json()["steps"], [])

    def test_public_api_never_exposes_internal_tool_or_provider_details(self):
        client = TestClient(main.app)
        secret_text = "PRIVATE_TOOL_QUERY secret provider stack"
        with patch("main.run_agent", return_value={
            "answer": "partial generated text", "complete": False,
            "steps": [{"tool": "search", "query": {"q": secret_text}, "result": secret_text}],
            "sources": [
                {"title": "Paper source", "url": "https://arxiv.org/abs/1"},
                {"title": "Unsafe source", "url": "javascript:alert(1)"},
            ],
        }):
            chat = client.post("/ask", json={"question": "Explain retrieval augmented generation"})

        self.assertFalse(chat.json()["complete"])
        self.assertEqual(chat.json()["answer"], "We couldn't complete this response. Please try again.")
        self.assertEqual(chat.json()["steps"], [])
        self.assertEqual(chat.json()["sources"], [{"title": "Paper source", "url": "https://arxiv.org/abs/1"}])
        self.assertNotIn(secret_text, chat.text)
        self.assertNotIn("partial generated text", chat.text)

        review_data = {
            "topic": "retrieval research", "papers": [{"citation_id": "P1", "title": "Source", "abstract": "Evidence", "url": "https://arxiv.org/abs/1"}],
            "repositories": [], "review": "## Retrieved evidence\n\nEvidence [P1].",
            "errors": {"arxiv": None, "github": None, "synthesis": "validation citations failed: secret stack"},
            "complete": False,
        }
        with patch("main.generate_literature_review", return_value=review_data):
            review = client.post("/literature-review", json={"topic": "retrieval research"})

        self.assertFalse(review.json()["complete"])
        self.assertEqual(review.json()["message"], "We couldn't complete the literature review. Please try again.")
        self.assertEqual(review.json()["errors"]["synthesis"], "The review could not be completed.")
        self.assertIn("https://arxiv.org/abs/1", review.text)
        self.assertNotIn("secret stack", review.text)


if __name__ == "__main__":
    unittest.main()
