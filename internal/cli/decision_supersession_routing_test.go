package cli

import (
	"io/fs"
	"path/filepath"
	"strings"
	"testing"

	haftpi "github.com/m0n0x41d/haft/packages/haft-pi"
)

// Pin the ordering and recovery contract in the source, every generated host
// skill, and the independently maintained condensed Pi skill and prompt.
func TestDecisionSupersessionRoutingCarriers(t *testing.T) {
	t.Parallel()
	bundle, err := currentSkillSourceBundle()
	if err != nil {
		t.Fatal(err)
	}
	var canonical string
	for _, skill := range bundle.Skills() {
		if skill.Name() == "h-decide" {
			canonical = string(skill.Content())
		}
	}
	want := supersessionRoutingSection(t, canonical)
	assertRoute := func(name, content string) {
		t.Helper()
		if strings.Contains(content, "superseding it first") {
			t.Fatalf("%s retains invalid supersession route", name)
		}
		if got := supersessionRoutingSection(t, content); got != want {
			t.Fatalf("%s differs from canonical supersession procedure", name)
		}
	}
	create := strings.Index(want, "create it once")
	link := strings.Index(want, "haft decision supersede <old-id> --new <returned-new-id> --reason")
	if create < 0 || link <= create {
		t.Fatal("replacement must be created once before linking returned ID")
	}
	for _, marker := range []string{
		"direct, explicit operator request", "exact returned", "leave the old record untouched",
		"never recreate", "conflicting terminal", "no MCP alias", "no execution authority",
		`haft_query(action="related", artifact_ref="<exact-id>")`,
		"same successor", "read-only", "supersedes", "active", "refresh_due",
		"only then correct", "Uncertain output or partial mutation", "never match by",
		"recency", "If recovery is ambiguous", "receipt alone is insufficient",
		"report partial state", "Retry only the link", "Read an existing successor only",
		"operator_confirmation_required",
	} {
		if !strings.Contains(want, marker) {
			t.Fatalf("routing procedure omits %q", marker)
		}
	}
	for _, path := range []string{"skills/h-decide/SKILL.md", "prompts/h-decide.md"} {
		content, err := fs.ReadFile(haftpi.Assets, path)
		if err != nil {
			t.Fatal(err)
		}
		assertRoute(path, string(content))
	}
	adapters, err := buildCurrentSkillAdapterRegistry()
	if err != nil {
		t.Fatal(err)
	}
	for _, adapter := range adapters {
		projection, err := adapter.renderer.Render(bundle, filepath.Join(t.TempDir(), string(adapter.definition.host)))
		if err != nil {
			t.Fatal(err)
		}
		record := projectionRecord(t, projection, "h-decide")
		found := false
		for _, output := range projection.Outputs() {
			if output.Path() == record.RenderedSkillPath {
				assertRoute(string(projection.Host()), string(output.Content()))
				found = true
			}
		}
		if !found {
			t.Fatalf("%s omitted generated h-decide", projection.Host())
		}
	}
}

func supersessionRoutingSection(t *testing.T, content string) string {
	t.Helper()
	_, section, found := strings.Cut(content, "## Replacing an existing decision\n")
	if !found {
		t.Fatal("missing replacement routing procedure")
	}
	section, _, _ = strings.Cut(section, "\n## ")
	return strings.TrimSpace(section)
}

func TestDecisionSupersessionRoutingVerifyCarriers(t *testing.T) {
	t.Parallel()
	bundle, err := currentSkillSourceBundle()
	if err != nil {
		t.Fatal(err)
	}
	var canonical string
	for _, skill := range bundle.Skills() {
		if skill.Name() == "h-verify" {
			canonical = string(skill.Content())
		}
	}
	section := func(content string) string {
		t.Helper()
		_, got, ok := strings.Cut(content, "## Replacement after verification\n")
		if !ok {
			t.Fatal("missing verification replacement procedure")
		}
		got, _, _ = strings.Cut(got, "\n## ")
		return strings.TrimSpace(got)
	}
	want := section(canonical)
	for _, marker := range []string{"measure", "terminal or otherwise noncurrent", "create no new record", "create the replacement first", "validate its exact new ID", "Never retry", "by recency", "partial state", "operator_confirmation_required", "supersedes"} {
		if !strings.Contains(want, marker) {
			t.Fatalf("missing %q", marker)
		}
	}
	assert := func(name, content string) {
		t.Helper()
		if strings.Contains(content, `haft_refresh(action="supersede"`) || strings.Contains(content, "waive / supersede") {
			t.Fatalf("%s retains blocked replacement route", name)
		}
		if section(content) != want {
			t.Fatalf("%s verification procedure differs", name)
		}
	}
	assert("canonical", canonical)
	for _, path := range []string{"skills/h-verify/SKILL.md", "prompts/h-verify.md"} {
		content, err := fs.ReadFile(haftpi.Assets, path)
		if err != nil {
			t.Fatal(err)
		}
		assert(path, string(content))
	}
	adapters, err := buildCurrentSkillAdapterRegistry()
	if err != nil {
		t.Fatal(err)
	}
	for _, adapter := range adapters {
		projection, err := adapter.renderer.Render(bundle, filepath.Join(t.TempDir(), string(adapter.definition.host)))
		if err != nil {
			t.Fatal(err)
		}
		record := projectionRecord(t, projection, "h-verify")
		found := false
		for _, output := range projection.Outputs() {
			if output.Path() == record.RenderedSkillPath {
				assert(string(projection.Host()), string(output.Content()))
				found = true
			}
		}
		if !found {
			t.Fatal("missing rendered h-verify")
		}
	}
}
