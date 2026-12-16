"""Build a factual log from exact inputs and completed execution records."""
from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parents[1]
names=['01-scope','02-dependencies','03-report','04-review','05-corrected-report','06-final-arithmetic']
headings=['Scope and overlap','Dependency analysis and evidence','Complete report draft','Source/rubric review','Corrected report','Final arithmetic and caption correction']
lines=['# Actual prompt log','', 'The six prompts below were composed and executed sequentially through read-only Codex CLI calls. Each input file, unedited final response and execution record is linked. These are actual inputs used for this rerun, not example prompts reconstructed afterward. Assistant-executed checks are not student verification. The original report combines the unedited stage5 response with the exact replacements returned by stage6. The current report also includes the separately recorded editorial amendments below; all six raw responses are preserved.','', 'The CLI used its configured default model. A specific model version was not exposed in the saved execution records and is not invented. Private raw CLI event logs are kept outside the repository; final responses and metadata are included here. Archived response Markdown preserves model output exactly; its evidence links target the final report root, rather than the archival responses folder.','', '| Run | Purpose | Exact input | Actual response | Execution record |','| --- | --- | --- | --- | --- |']
for name,title in zip(names,headings):
 m=json.loads((r/'responses'/(name+'.execution.json')).read_text());p=r/'prompts'/(name+'.txt');out=r/'responses'/(name+'.md')
 assert m['exit_code']==0 and out.stat().st_size>0,name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==m['prompt_sha256'],name
 assert hashlib.sha256(out.read_bytes()).hexdigest()==m['response_sha256'],name
 lines.append(f'| {name[:2]} | {title} | [prompt](prompts/{name}.txt) | [response](responses/{name}.md) | [metadata](responses/{name}.execution.json) |')
lines.extend(['','## Interrupted attempt','', 'The first stage3 attempt was interrupted before a final response. Its process was later confirmed absent, its output file was empty and no completion metadata remained. The same input was executed again; the successful rerun is the response linked above. [Recorded attempt](responses/03-report.attempts.json). Stage1 launch timestamps were not captured; subsequent successful calls record actual UTC launch/finish times.','', '## Tool work between model calls','', 'The orchestrating assistant captured fresh baseline source extracts, Python2.7 AST inventory, Git history/blame/tree output and exact-version Django source-check metadata. The analyzer was reused unchanged from commit8bf8e52; it is an inherited tool, not newly authored by the student. Commands and baseline are in [command-manifest.json](evidence/command-manifest.json). Evidence screenshots display real captured output; they are not simulated terminal sessions. The assistant also rendered graphs/report and checked the resulting artifacts.',''])
amendments=json.loads((r/'editorial-amendments.json').read_text())
lines.extend(['## Later assistant-assisted editorial updates', '',
 'The assistant also clarified the boundary with Anas’s CR, recorded the shared sender risk, checked GitHub display and links, and updated submission/rendering status after the student approved the report. These later chat edits are not additional CLI runs. The six response files above remain the original model outputs; they do not by themselves equal the current amended report.', '',
 'Exact report replacements and user requests are retained in [editorial-amendments.json](editorial-amendments.json). The initial recorded request was:', '',
 '> '+amendments['request'], ''])
for update in amendments.get('follow_up_updates', []):
 lines.extend(['Follow-up user request ('+update['date']+'):', '', '> '+update['request'], ''])
lines.extend(['The assistant generated the report drafts, suggested all 24 CIS rows, helped review/correct them, and prepared the diagrams, evidence displays and submission. Hash checks verify the recorded inputs and outputs; they do not establish independent student authorship. The student’s subsequent review confirmation is recorded below. No specific CLI model version or level of limited AI use is invented.', ''])
attestation=amendments['student_review_attestation']
lines.extend(['## Student review confirmation', '',
 'On '+attestation['date']+', after reviewing this AI-use log, the student stated:', '',
 '> '+attestation['statement'], '',
 'This records the student’s confirmation that they checked, reviewed and approved the report and supporting material, including this AI-use log. The account of AI assistance and the original prompt/response records remain unchanged.', ''])
for name,title in zip(names,headings):
 text=(r/'prompts'/(name+'.txt')).read_text()
 lines.extend([f'## Prompt {name[:2]} — {title}','','```text',text.rstrip(),'```',''])
(r/'prompt-log.md').write_text('\n'.join(lines).rstrip()+'\n')
print('Built exact prompt log for six completed calls; input/output hashes verified.')
