# 가이드 예약 발행 큐
| 발행일(12:30 KST) | slug |
|---|---|
| 2026-12-08(화) | 2026-12-08-short-selling-amount-vs-ratio-guide |
| 2026-12-10(목) | 2026-12-10-institution-foreign-top5-flow-reading-guide |
| 2026-12-14(월) | 2026-12-14-cross-stocks-sync-buy-sell-divergence-data |
| 2026-12-16(수) | 2026-12-16-customer-deposit-vs-kospi-data |
| 2026-12-18(금) | 2026-12-18-investor-flow-preliminary-vs-final |
| 2026-12-21(월) | 2026-12-21-corporate-diary-orders-economy |
| 2026-12-22(화) | 2026-12-22-regular-close-vs-after-market-price |

발행 절차 (예약 작업이 따름):
1. add_repo kimpobblare1/kemi (push), kimpobblare1/gemidata-data (push)
2. git clone -q --depth 1 -b automation https://github.com/kimpobblare1/gemidata-data /home/claude/auto
3. git clone -q --depth 1 https://github.com/kimpobblare1/kemi /home/claude/site
4. python3 /home/claude/auto/auto/publish_guide.py /home/claude/site <slug>
5. cd /home/claude/site && git add -A && git -c user.name="gemidata-bot" -c user.email="actions@users.noreply.github.com" commit -m "guide: <slug>" && git pull --rebase origin main && git -c push.negotiate=true push origin HEAD:main
6. git ls-remote origin main == git rev-parse HEAD 확인
