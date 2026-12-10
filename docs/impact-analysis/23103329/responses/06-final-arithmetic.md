{
  "findings": [
    "The 24 CIS rows comprise 11 modify/create rows (S1–S3, C01–C05, N01–N03) and 13 retest-only rows (C06–C18). Unique-file counts remain 7 existing edits + 3 new + 11 other retest-only = 21; ripple counts remain 3 L0, 11 L1, 4 L2 and 6 N/A.",
    "The baseline caption must describe focused source-backed paths without claiming every existing candidate node is drawn.",
    "Remove the standalone subsequent-orchestration paragraph while retaining diagram captions and references."
  ],
  "replacements": [
    {
      "old": "| Component rows requiring modification/creation | 10 |",
      "new": "| Component rows requiring modification/creation | 11 |"
    },
    {
      "old": "| Component rows requiring retest only | 14 |",
      "new": "| Component rows requiring retest only | 13 |"
    },
    {
      "old": "*Baseline relationship diagram: consumer → provider, including root routes → monitor routes → views, model consumers → model, and rendering owners → templates. Existing component inventory: S1–S3 and C01–C18, 21 nodes. C16–C18 are configuration providers, not outward ripple levels. N01–N03 are absent from the baseline and excluded from this diagram.*",
      "new": "*Baseline relationship diagram: focused source-backed dependency paths, with arrows directed from consumer → provider, including root routes → monitor routes → views, model consumers → model, and rendering owners → templates. Not every existing candidate component is individually drawn. C16–C18 are configuration providers, not outward ripple levels. Proposed N01–N03 are absent from the baseline and excluded from this diagram.*"
    },
    {
      "old": "The diagrams are package references for subsequent orchestration. No image generation or completed rendering check is claimed for this read-only stage.\n\n",
      "new": ""
    }
  ]
}