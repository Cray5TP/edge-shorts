<p align="center"><img src="assets/hero.ko.png" alt="이미지 4장과 대본으로 19.8초 만에 내레이션 쇼츠 완성 (실측)" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-338ced?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/tests-10_passing-00a888?style=flat-square" alt="테스트 10개 통과">
  <img src="https://img.shields.io/badge/sample_short-19.8_s_command_to_mp4-d28e05?style=flat-square" alt="명령부터 mp4까지 19.8초">
</p>

<h1 align="center">🎬 대본과 이미지 4장을 넣으면<br>19.8초 만에 1080x1920 내레이션 쇼츠가 나와요.</h1>

<h3 align="center">한 줄이 한 장면이에요. 무료 edge-tts 내레이션, 켄 번즈 줌, 자막 입히기까지 9:16, 16:9, 1:1로 만들어요.<br>실제 샘플로 쟀어요: 문장 4개, 코드로 그린 이미지 4장, 목소리 en-US-AriaNeural.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 19.8 초</h2><b>명령부터 mp4 완성까지</b><br><sub>3번 중앙값, 범위 16.7–22.5초</sub></td>
<td align="center" width="33%"><h2>🎞️ 25 초</h2><b>1080x1920, 2.04 MB</b><br><sub>H.264 + AAC, 자막 입힘</sub></td>
<td align="center" width="33%"><h2>📐 41.2 초</h2><b>세 비율을 한 번에</b><br><sub>2.04 + 1.93 + 1.34 MB</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="샘플 쇼츠에서 뽑은 프레임 4장과 시간, 파일 크기" width="100%"></p>

<p align="center"><img src="assets/preview.gif" alt="샘플 쇼츠 7초 미리보기" width="30%"></p>

<p align="center"><sub>샘플 7초를 줄인 미리보기예요. 25초 전체 파일은 <a href="assets/sample.mp4">assets/sample.mp4</a>(2.04 MB)예요. 입력은 <a href="examples/sample/script.txt">대본</a>과 <a href="examples/sample/pics">이미지 4장</a>이에요.</sub></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 입력으로 준 그림 네 장이에요. 오른쪽은 그림과 대본 네 줄로 `edge-shorts`가 만든 25초 쇼츠에서 장면마다 한 프레임씩 뽑은 것으로, 내레이션과 자막, 느린 확대가 들어가 있어요. 저장소의 `assets/sample.mp4`에서 `python analysis/before_after.py`로 만들었어요.

## 🤔 왜 만들었나요

대본과 이미지로 내레이션 슬라이드쇼 쇼츠를 손으로 만들려면 목소리를 녹음하거나 합성하고, 이미지마다 길이를 맞추고, 줌을 넣고, 자막을 입혀야 해요. `edge-shorts`는 유료 API 없이 입력 두 가지로 이걸 해 줘요.

| 넣는 것 | 나오는 것 |
|---|---|
| 대본 한 줄 = 한 장면 | 장면마다 내레이션 클립과 자막 하나 |
| `.png` / `.jpg` 폴더 | 이미지마다 천천히 줌. 투명 PNG는 검은 배경이 아니라 자기 자신을 흐리게 깐 배경 위에 놓여요 |
| 그 외엔 없음 | 장면 길이는 실제 내레이션 길이(+여유)를 따르고, 전체 최소 길이(기본 25초)까지 늘려요 |
| 선택: `--bgm`, `--lut`, 제목 줄 | 페이드아웃되는 배경음악, `.cube` 색보정, 위쪽 제목 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="python -m edge_shorts, ffprobe, stat 실제 출력" width="88%"></p>

Python 3.10 이상과 **PATH에 ffmpeg + ffprobe**가 필요해요(`ffmpeg -version`이 돼야 해요. libx264, libass, libmp3lame이 필요한데 보통 빌드에는 다 있어요).

```bash
pip install edge-shorts
```

저장소에서 바로 쓰려면 `python -m edge_shorts ...`가 `edge-shorts ...`와 같아요.

## 사용법

`script.txt`:

```text
The first fact | Honey never really spoils.
Archaeologists found edible honey in ancient tombs.
Last line, no headline.
```

```bash
# 9:16 쇼츠 -> result-9x16.mp4
edge-shorts script.txt --images pics/ --out result.mp4

# 여러 비율을 한 번에, 음악과 색보정
edge-shorts script.txt --images pics/ --out result.mp4 --ratio 9:16,16:9,1:1 --bgm music.mp3 --lut grade.cube

# 다른 목소리(목록: edge-tts --list-voices)와 자막 글꼴 지정
edge-shorts script.txt --images pics/ --out result.mp4 --voice ko-KR-SunHiNeural --font "Noto Sans CJK KR"

# 시스템에 설치하지 않은 글꼴
edge-shorts script.txt --images pics/ --out result.mp4 --font "Pretendard" --fonts-dir ./fonts
```

옵션: `--ratio`(`9:16`, `16:9`, `1:1`), `--voice`, `--bgm`, `--lut`, `--font`, `--fonts-dir`, `--min-seconds`. 이미지는 파일 이름순 `.png/.jpg/.jpeg`이고, 장면이 더 많으면 처음부터 다시 써요.

### 글꼴

`--font`는 libass가 보는 글꼴 패밀리 이름이에요. 지정하지 않으면 내장 목록(Pretendard, NanumSquareRound, Noto Sans CJK KR, Arial, DejaVu Sans) 중 먼저 설치된 걸 써요. Windows·macOS·Linux 일반 글꼴 폴더와 `--fonts-dir`을 찾아봐요. 아무것도 없으면 `Sans`를 넘기고 libass/fontconfig가 대체 글꼴을 골라요. 한국어·일본어·중국어 자막은 CJK 글꼴이 설치돼 있어야 해요.

## 📊 결과

Windows PC 한 대(Python 3.12, ffmpeg N-118175, edge-tts용 인터넷)에서 처음부터 끝까지 만든 샘플 하나예요. [문장 4개](examples/sample/script.txt)(291자), 코드로 그린 이미지 4장, `en-US-AriaNeural`, 기본 옵션이에요. 내레이션만 22.3초라서 기본 최소 길이 25초가 적용돼요.

- **명령부터 mp4 완성까지 19.8초**(3번 중앙값: 22.5, 19.8, 16.7초). 결과는 25초, 1080x1920, 2.04 MB예요.
- **세 비율을 한 번에: 41.2초**(9:16 2.04 MB, 16:9 1.93 MB, 1:1 1.34 MB). 목소리는 한 번만 합성해서 같이 써요.
- **시간이 가는 곳**(위 3비율 실행): 목소리 13초, 켄 번즈 클립 13.6초, 자막+mux 13.6초, 오디오 패딩과 이어 붙이기 0.9초.

<table><tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="그림 1 소요 시간"><br><sub><b>그림 1</b> 명령부터 mp4까지: 한 비율 16.7–22.5초, 세 비율 41.2초.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="그림 2 단계별 시간"><br><sub><b>그림 2</b> 목소리, 클립, mux가 각각 약 3분의 1이에요.</sub></td>
</tr><tr>
<td><img src="assets/fig3.ko.png" alt="그림 3 파일 크기"><br><sub><b>그림 3</b> 비율별 파일 크기: 1.34–2.04 MB.</sub></td>
<td><img src="assets/fig4.ko.png" alt="그림 4 길이"><br><sub><b>그림 4</b> 내레이션 22.3초 + 여유가 25초보다 짧아서 장면을 늘렸어요.</sub></td>
</tr></table>

## 🔬 직접 재보기

```bash
python analysis/measure_sample.py          # 시간 재기 3번 + 3비율 1번, analysis/results.json 생성 (인터넷 필요)
python assets/src/build.py && python assets/src/render.py   # 그림 다시 그리기 (playwright 필요)
```

## ⚙️ 동작 방식

1. `edge-tts`가 줄마다 음성을 합성하고(실패하면 3번까지 재시도), `ffprobe`로 길이를 재요.
2. 장면마다 이미지를 흐리게 키운 배경 위에 `zoompan` 클립을 만들고 이어 붙여요.
3. 내레이션 클립은 장면 길이만큼 무음으로 채워서 이어 붙여요.
4. 비율마다 ASS 자막 파일을 만들어 ffmpeg `subtitles` 필터로 입히고, 선택한 LUT와 음악 믹스도 함께 처리해요.

## ⚠️ 한계

- edge-tts는 비공식 클라이언트로 Microsoft Edge 온라인 음성 서비스를 써요. 인터넷이 필요하고, 예고 없이 바뀌거나 막힐 수 있어요. 사용 목적에 맞는 Microsoft 약관을 확인하세요. 줄을 하나씩 순서대로 합성하고 추가 병렬 부하는 주지 않아요.
- 시간에는 네트워크가 들어가요. 이 샘플은 3번 재서 16.7–22.5초였고, 대본이 조금 달랐던 같은 PC의 이전 실행은 14.5–24.6초였어요. 정확한 값이 아니라 "약 20초"로 읽어 주세요.
- PC 한 대, 4장면 샘플 하나예요. 긴 대본은 줄마다 TTS 호출과 클립이 하나씩 늘어요.
- 자막 줄바꿈은 글자 수(18) 기준이에요(하이픈이 든 단어는 끊지 않아요). CJK·짧은 줄에 맞춘 값이라 다른 언어의 긴 단어는 어색하게 감길 수 있어요.
- 캔버스는 1080x1920, 1920x1080, 1080x1080, 30fps로 고정이에요. 자막은 화면에 입히기만 하고 별도 자막 파일은 내보내지 않아요.
- 샘플 이미지는 HTML로 그린 그림이에요. 실제 사진은 파일 크기만 바꾸고 시간은 크게 바꾸지 않아요.

## 🧪 테스트

```bash
pip install -e ".[test]"
pytest -q
```

TTS는 가짜로 대체돼서 테스트는 오프라인이에요. 렌더 테스트는 ffmpeg가 있어야 하고 없으면 건너뛰어요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주시고, 만든 결과도 알려 주세요.

## 📄 라이선스

MIT, [LICENSE](LICENSE) 참고.
