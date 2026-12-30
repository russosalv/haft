package artifact

import (
	"reflect"
	"strings"
	"testing"
)

func TestMaintenanceJudgmentReplacementRecommendations(t *testing.T) {
	task := MaintenanceTask{DecisionRef: "dec-exact-old"}
	baseline := `haft_decision(action="baseline", decision_ref="dec-exact-old") # only after operator approves drift as benign`
	for _, tc := range []struct {
		recommendation string
		unchanged      []string
	}{
		{JudgmentRecommendationReviewMaterialDrift, []string{baseline, `haft_refresh(action="reopen", artifact_ref="dec-exact-old", reason="material drift after judgment review")`}},
		{JudgmentRecommendationReviewUnprovenDrift, []string{baseline, `haft_refresh(action="reopen", artifact_ref="dec-exact-old", reason="material drift after judgment review")`}},
		{JudgmentRecommendationReopenOrSupersede, []string{`haft_refresh(action="reopen", artifact_ref="dec-exact-old", reason="R_eff degraded after judgment review")`}},
	} {
		t.Run(tc.recommendation, func(t *testing.T) {
			got := maintenanceJudgmentSuggestedCommands(task, maintenanceJudgmentClass{recommendation: tc.recommendation})
			if len(got) != len(tc.unchanged)+1 {
				t.Fatalf("suggestions = %#v", got)
			}
			if !reflect.DeepEqual(got[:len(tc.unchanged)], tc.unchanged) {
				t.Fatalf("other recommendations changed: %#v", got)
			}
			pointer := got[len(got)-1]
			for _, want := range []string{
				"Only on a direct, explicit operator request for the exact replacement and scope",
				`h-decide "Replacing an existing decision"`,
				`exact old ID "dec-exact-old" and require it current`,
				"create the replacement first and validate its exact returned new ID",
				"then use manual CLI supersession",
				"independently verify both records and lineage",
			} {
				if !strings.Contains(pointer, want) {
					t.Errorf("replacement pointer missing %q: %s", want, pointer)
				}
			}
			for _, suggestion := range got {
				if strings.Contains(suggestion, `haft_refresh(action="supersede"`) || strings.Contains(suggestion, "dec-...") {
					t.Errorf("blocked or fabricated supersession command: %s", suggestion)
				}
			}
		})
	}
}
