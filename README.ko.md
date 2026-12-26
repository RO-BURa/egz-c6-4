# (ℤ/6)⁴의 Erdős–Ginzburg–Ziv 상수: s(C₆⁴) = 85

계산과 문서 작성에 AI Assistant를 사용함.

## 결과

- 알려진 범위: 85 ≤ s(C₆⁴) ≤ 89 (하한: Wang–Zeng, Elsholtz arXiv 2610.35819 참고. 상한: 부분군 논법 48 + s(C₃⁴) = 89).
- 이 폴더의 계산: 길이 88, 87, 86, 85의 0합-6 없는 수열이 없음. 길이 84 예가 이미 있으므로 **s(C₆⁴) = 85**.
- 길이 85는 약 27만 7천 가지 경우를 부분 다중집합으로 줄여 확인함(1단계 7164류 중 3964류, 2단계 2만 2120류가 모두 불가능). 모든 원래 경우가 불가능한 류에 들어감을 따로 짠 코드로 확인했고(빠진 것 0), 경우 목록도 독립 구현과 정확히 일치함(ν=16: 27만 6834가지, ν=15: 249가지). 불가능 류 2만 6084개 전체를 따로 짠 프로그램(Glucose)으로 다시 풀어 모두 불가능임을 확인함.

## 논증 요약

1. C₆⁴ = F₂⁴ × F₃⁴로 쓰고, mod 3 부분에서 합이 0인 세 항 묶음을 최대한 뽑음. 두 묶음의 라벨(mod 2) 합이 같으면 6항 영합이 생기므로 묶음은 16개 이하. 남는 항은 AG(4,3)의 캡 위에 각 2번 이하이므로 40개 이하.
2. 길이 85~88이면 남는 항은 20점 캡(유일, 직접 재확인) 거의 전체에 놓임. 묶음 하나를 남는 항과 바꾸는 교환 논법으로 가능한 묶음 모양을 좁힘(code/compat.py).
3. 한 점에 놓인 라벨들의 3항 합 집합이 점마다 서로소라는 조건과 교환 보조정리(NOTES.md의 Lemma A, B)로 라벨 패턴을 좁힘.
4. 남은 모든 경우를 SAT로 확인. 길이 88은 9가지, 87은 63가지, 86은 7187가지, 85는 27만 7083가지이며, 모두 서로 다르게 짠 두 개 이상의 프로그램으로 확인함. 축소 단계(2~3번)도 따로 다시 짠 코드(code/indep_reduce.py)로 같은 경우 수(9, 63, 7187, 27만 6834)가 나오고 모든 경우가 풀린 목록에 들어 있음을 확인함.

## 파일

- NOTES.md: 논증 단계와 결과 (영어)
- code/: 계산 코드 (Python, python-sat 사용)
- certs/: 길이 88 주된 경우의 지연 절(lazy clause) 증명서
- cases/: 경우별 SAT 결과 (jsonl). 길이 85는 patterns85.json(1단계 류), pchunks*/(1단계 결과), stage2/(2단계 류와 결과)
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
# 길이 85 (cases/todo/는 크기 때문에 빠져 있음: 아래 enum으로 다시 만듦)
python3 code/chunks.py enum L85a 0      # L85a 1, L85b 0, 1, 2도 같은 방식
python3 code/patterns85.py classes      # 1단계 류 7164개
python3 code/pwork.py 0 1               # 1단계 SAT
python3 code/stage2.py classes cases/pchunks cases/pchunks2   # 2단계 류
python3 code/stage2.py work 0 1         # 2단계 SAT
python3 code/vcheck85.py                # 독립 포함 검사
```
