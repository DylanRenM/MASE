from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def test_spec_template_has_journey_layer_with_four_fields():
    spec = read("templates/specs/_capability_/spec.md")

    assert "### Journey" in spec
    for field in ("path", "data flow", "branch", "acceptance"):
        assert field in spec
    # 两层测试：流程测试用例 + 场景测试用例
    assert "流程测试用例" in spec
    assert "场景测试用例" in spec


def test_spec_template_merges_contract_into_scenario_test():
    spec = read("templates/specs/_capability_/spec.md")

    assert "功能契约并入场景测试" in spec


def test_proposal_template_has_requirement_layer_impact():
    proposal = read("templates/proposal.md")

    assert "Requirement Layer Impact" in proposal
    assert "变更层次" in proposal
    assert "业务流程" in proposal


def test_requirement_agent_locates_change_layer_and_flow_impact():
    agent2 = read("agents/agent-2-requirements/SKILL.md")

    assert "Journey" in agent2
    assert "层次" in agent2
    assert "业务流程" in agent2


def test_requirement_agent_completes_flow_test_case_and_scenario_design():
    agent2 = read("agents/agent-2-requirements/SKILL.md")

    assert "流程测试用例" in agent2
    assert "产品经理确认" in agent2
    assert "场景测试用例" in agent2


def test_development_agent_implements_scenario_test_case():
    agent3 = read("agents/agent-3-development/SKILL.md")

    assert "流程测试用例" in agent3
    assert "场景测试用例" in agent3


def test_core_rules_state_requirement_layering_and_two_layer_tests():
    rules = read("project-rules.md")

    assert "以功能为核心" in rules
    assert "业务流程" in rules
    assert "流程测试用例" in rules
    assert "场景测试用例" in rules
