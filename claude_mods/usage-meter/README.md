# usage-monitor

Claude Code 모드: `/meter` 로 여는 실시간 사용량 창.

- Claude: 5시간·주간 남은 한도, 오늘/5시간/7일 토큰, 일별·시간별·모델별 (`~/.claude/projects` 로그)
- Codex: 30일 한도 남은 %, 리셋 시각, 일별 토큰 (`~/.codex/sessions` 로그)
- 30초마다 자동 갱신. 모델 호출 없음, 로컬 로그만 읽음.

설치: 이 폴더를 `~/.claude/mods/usage-meter` 로 둔다 (Windows 전용: PowerShell 스크립트 사용).

## 다른 PC 에 설치
```powershell
git pull
Copy-Item -Recurse claude_mods\usage-meter $HOME\.claude\mods\usage-meter
```
Claude Code 를 다시 열고 `/meter`. (Claude 로그는 `~/.claude/projects`, Codex 로그는 `~/.codex/sessions` 에서 읽는다. Codex 가 없으면 그 부분만 비어 있다.)
`.claude-plugin/types/` 는 Claude Code 가 자동 생성하는 타입 정의라 저장소에 넣지 않았다.
