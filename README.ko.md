# (ℤ/6)⁴의 Erdős–Ginzburg–Ziv 상수 상한

계산과 문서 작성에 AI Assistant를 사용함.

## 결과

- 알려진 범위: 85 ≤ s(C₆⁴) ≤ 89 (하한: Wang–Zeng, Elsholtz arXiv 2610.35819 참고. 상한: 부분군 논법 48 + s(C₃⁴) = 89).
- 이 폴더의 계산: **s(C₆⁴) ≤ 86** (길이 88, 87, 86의 0합-6 없는 수열이 없음). 따라서 85 ≤ s(C₆⁴) ≤ 86.
- 길이 85: 일부 유형만 확인(85c). 나머지 유형(85a, 85b)은 경우 수가 많아 아직 돌리지 않음.

## 논증 요약

1. C₆⁴ = F₂⁴ × F₃⁴로 쓰고, mod 3 부분에서 합이 0인 세 항 묶음을 최대한 뽑음. 두 묶음의 라벨(mod 2) 합이 같으면 6항 영합이 생기므로 묶음은 16개 이하. 남는 항은 AG(4,3)의 캡 위에 각 2번 이하이므로 40개 이하.
2. 길이 85~88이면 남는 항은 20점 캡(유일, 직접 재확인) 거의 전체에 놓임. 묶음 하나를 남는 항과 바꾸는 교환 논법으로 가능한 묶음 모양을 좁힘(code/compat.py).
3. 한 점에 놓인 라벨들의 3항 합 집합이 점마다 서로소라는 조건과 교환 보조정리(NOTES.md의 Lemma A, B)로 라벨 패턴을 좁힘.
4. 남은 모든 경우를 SAT로 확인. 길이 88은 9가지, 87은 63가지, 86은 7187가지이며, 모두 서로 다르게 짠 두 개 이상의 프로그램으로 확인함. 축소 단계(2~3번) 코드는 한 벌뿐이라 독립 재구현은 아직 안 함.

## 파일

- NOTES.md: 논증 단계와 결과 (영어)
- code/: 계산 코드 (Python, python-sat 사용)
- certs/: 길이 88 주된 경우의 지연 절(lazy clause) 증명서
- cases/: 경우별 SAT 결과 (jsonl)
- checks/: 독립 재확인 기록

## 다시 돌리는 법

```
pip install python-sat numpy
python3 code/cap20_unique.py        # 21-캡 없음, 20-캡 유일
python3 code/v4stab.py              # Stab(V4), 4점 부분집합 궤도
python3 code/partlam.py             # 라벨 분할별 최소 |Lambda|
python3 code/cases.py L88           # 길이 88 (9가지)
python3 code/cases.py L87           # 길이 87 (63가지)
python3 code/shapecheck.py cases/L87.jsonl   # 독립 재확인
```
