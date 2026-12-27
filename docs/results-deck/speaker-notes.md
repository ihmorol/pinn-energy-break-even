# results-deck: script

## 1. Our study

- **00:01** This is our study of PINNs and classical solvers. First the question, then the method, the results and the answer.

## 2. The question

- **00:11** A chip designer needs many temperature maps. One query is one new cooling setting in, and one full map out. A classical solver solves again for every query. (source: paper Sec. 1)
- **00:22** A PINN is trained once from the heat equation. So it starts with a high cost, and then every query adds a little. (source: paper Sec. 1)
- **00:32** Where the lines meet is the break-even point. We ask after how many queries the PINN covers its training energy. If its query costs more, the lines never meet. (source: paper Eq. 4)

## 3. The gaps

- **00:45** The break-even formula is already known. But published numbers go from about 70 queries to more than a million, and we cannot tell if the network or the solver is the reason. (source: paper Tables 1, 2 and 10; winkler2026, zhang2026)
- **00:58** Our study answers each gap. The main idea is that we keep the same trained network and change only the solver. (source: paper Table 2)

## 4. The chip

- **01:08** This is our test chip, W1. It is 1 millimetre wide, with three layers and ten small heat sources. Heat leaves only through the top and the bottom. (source: paper Fig. 3)
- **01:19** When the cooling changes, the entire map changes. Here is the same cut at four cooling settings. The hottest point goes from 8.8 to 21.9 kelvin above the air. (source: paper Fig. 4)

## 5. The method

- **01:33** We fix the chip and two error targets, 1 percent and 0.1 percent. Then we run one solver in five ways, and a short check says what to expect. (source: paper Fig. 2)
- **01:44** Only then we train the PINN, three times. Both methods must pass the same accuracy check, and the worst of 20 new cooling pairs decides. (source: paper Sec. 3.3)
- **01:55** Then we measure many queries on one PC and calculate the break-even point. We repeat this for each of the five ways. The full diagram is in the backup slides. (source: paper Algorithm 2, Sec. 4.1)

## 6. Five ways

- **02:08** Step 1 is the simplest. It uses a very fine grid and builds everything again for each query. Step 2 takes the cheapest grid that still meets the target. (source: paper Table 4)
- **02:20** Step 3 keeps what does not change. Step 4 also starts from one stored map. Step 5 solves many small problems directly, but it needs even layers. (source: paper Table 4)
- **02:31** At the 1 percent target the grid goes from 550,000 cells to 275, and it is still accurate enough. (source: experiments/w1-rerun; paper Tables 6 and 7)

## 7. Accuracy

- **02:41** First the practice chip, W0, where the exact answer is known. The solver passed. One network failed with 4.8 percent. Three connected networks passed the 1 percent target, but not 0.1 percent. (source: paper Sec. 5.1, Fig. 5)
- **02:54** On the real chip, both methods pass both targets. So the comparison is fair: both do the same job. (source: paper Table 6)

## 8. Training

- **03:03** This is the error during the training. For the 1 percent target the training stops after about 500 steps, in about 16 seconds. The stricter target needs 30,000 steps and 14 minutes. (source: paper Fig. 6, Table 5)
- **03:16** So the stricter network costs about 60 times more energy to train. All three trainings passed at both targets. (source: paper Table 5)

## 9. Main result

- **03:25** This is the main result: how many queries the PINN needs to cover its training energy. Against the simplest solver it is 18 at the 1 percent target, and 1,000 at the stricter one. (source: experiments/w1-rerun; paper Tables 6 and 7)
- **03:39** In step 2 we only take away the extra accuracy, and the number jumps to 52,000 and 100,000. In step 3 the two queries cost almost the same at 1 percent, so we cannot tell. (source: experiments/w1-rerun; paper Tables 6 and 7)
- **03:53** Against steps 4 and 5 the PINN never covers its training energy. The network is the same in every row of a column. Only the solver changed. (source: experiments/w1-rerun; paper Tables 6 and 7)

## 10. Energy and time

- **04:05** This is the same result as a figure. Left is energy and right is time. In both, a better solver moves the point up, and at step 5 it is never. (source: paper Fig. 7)
- **04:18** But energy and time do not always agree. At step 4 and the stricter target the PINN is faster, so in time there is a point. In energy there is none, because it also uses the graphics card. (source: experiments/w1-rerun; paper Tables 6 and 7)

## 11. What we count

- **04:35** The number also depends on what we count. One training gives 16, and our number is 18. With the earlier run, where we learned the good settings, it is 6,000. (source: paper Table 8)
- **04:47** If we also count the search for the cheapest query settings, the PINN is better than step 2 at 1 percent. Against step 5 it is still never. (source: paper Sec. 5.3)
- **04:58** And a faster network alone does not solve it. Even if a query were free, the PINN would need at least 81,000 queries against step 5. (source: paper Eq. 5, Table 7)

## 12. Short check

- **05:10** Can we know the answer before the training? The short check said yes or no correctly in all 16 cases that it answered. In 2 more it was too close to call. (source: paper Sec. 5.4)
- **05:23** The number of queries is harder. At 1 percent it was 25 to 34 times too high, because the check expected the full training and it stopped early. (source: paper Sec. 5.4)
- **05:35** When the training is long, the check can save a lot of energy. When it is short, it does not help. (source: paper Sec. 5.4)

## 13. Hypotheses

- **05:45** We wrote eight hypotheses before the first run on this chip. The first two are supported. (source: paper Table 9)
- **05:52** Numbers 3 and 4 depend on the solver step. Number 7 is not supported, because the predicted number was too high at 1 percent. (source: paper Table 9)
- **06:02** Number 6 is open, and numbers 5 and 8 were not tested. (source: paper Table 9)

## 14. Other studies

- **06:08** Our result fits with the published studies. Where one solver run is slow, the break-even point comes early. Where it is fast, it is very late or there is none. (source: paper Table 10)
- **06:21** So a PINN has a better chance where even a well-tuned solver stays slow. We have not tested such a problem yet. (source: paper Sec. 6.1)

## 15. Four rules

- **06:31** From these results we give four rules. First improve the solver. Then measure one query of an untrained network. If it is not cheaper, do not train. (source: paper Sec. 6.2)
- **06:42** Then divide the training cost by the cost of one solver query, to see the smallest useful number of queries. If both checks are good, train. (source: paper Sec. 6.2)

## 16. Limits and next

- **06:54** Our limits: one chip and one PC. This run was planned after an earlier one on the same chip, which had no break-even point in time. And we read counters inside the PC, not a wall meter. (source: paper Sec. 6.3)
- **07:09** Next we want a problem where even a well-tuned solver is slow, a second PC with a wall meter, and the two hypotheses that are not tested. (source: paper Sec. 7; Table 9)

## 17. The answer

- **07:21** So when does a PINN cover the energy of its training? For the same network, the answer goes from 18 queries to never. It depends on the solver. (source: experiments/w1-rerun; paper Tables 6 and 7)
- **07:33** A break-even number should always come with the solver, its accuracy and the costs that are counted. As far as our search shows, no earlier study measured this with the same trained network. (source: paper Sec. 7)

## 18. Backup: method

- **07:48** This is the full diagram of the method from the paper. Parts 1 to 4 are on the left and part 5 is on the right. (source: paper Fig. 2)

## 19. Backup: numbers

- **08:00** These are all measured costs and break-even points of the final run, for both targets. (source: paper Table 7)
