stamp = FUN_0011a820(level, table[level * 8 + slot]);
state[STAMP] = stamp;
correct = FUN_0011ac90(level, stamp);
mistakes += (correct == 0);
