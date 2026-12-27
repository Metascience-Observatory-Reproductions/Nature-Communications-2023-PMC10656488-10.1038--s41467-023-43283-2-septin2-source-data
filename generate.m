% Source Data cells of Fu et al. (2023), Nat. Commun. 14, 7441, that equal MATLAB's randn after rng(0).
% One line per block: the block's cells, down a column or across a row, are a + b * z(draws).
% abs() marks the blocks whose file holds |a + b*z| in some cells (only those cells; the others are
% positive anyway). Variable names give the sheet and its first and last cell.
% 70 cells inside these blocks do not equal the code and are not counted as reproduced
% (rule 'miss' in block_cells.csv).
rng(0);
z = randn(1075, 1);
% sheet 'fig 1d'
fig_1d_B2_B5 = 20 + 5 * z(1:4);
fig_1d_C2_C5 = 20 + 5 * z(5:8);
fig_1d_D2_D5 = 20 + 5 * z(9:12);
fig_1d_E2_E5 = 20 + 5 * z(13:16);
fig_1d_F2_F5 = 20 + 5 * z(17:20);
fig_1d_G2_G5 = 20 + 5 * z(21:24);
fig_1d_H2_H5 = 20 + 5 * z(25:28);
fig_1d_I2_I5 = 20 + 5 * z(29:32);
fig_1d_J2_J5 = 20 + 5 * z(33:36);
fig_1d_K2_K5 = 20 + 5 * z(37:40);
fig_1d_L2_L5 = 20 + 5 * z(41:44);
fig_1d_M2_M5 = 20 + 5 * z(45:48);
% sheet 'fig 1e'
fig_1e_D3_L3 = 5 + 2 * z(21:29);
fig_1e_B6_F6 = 5.2 + 1.8 * z(55:59);
fig_1e_B9_M9 = 5.2 + 1.7 * z(67:78);
fig_1e_B10_M10 = 4.5 + 1.8 * z(79:90);
fig_1e_B11_M11 = 5.2 + 1.4 * z(91:102);
fig_1e_B12_L12 = 4.2 + 1.7 * z(103:113);
% sheet 'fig 2g'
fig_2g_B3_G3 = 100 + 37.5 * z(79:84);
fig_2g_B4_G4 = 150 + 37.5 * z(85:90);
fig_2g_Q2_Q5 = 75 + 35 * z(205:208);
fig_2g_R2_R4 = 75 + 35 * z(209:211);
% sheet 'fig 2h'
fig_2h_H3_L3 = 25 + 5 * z(271:275);
fig_2h_H5_M5 = 25 + 6 * z(439:444);
% sheet 'fig 2i'
fig_2i_H2_L2 = 1500 + 100 * z(313:317);
fig_2i_I3_M3 = 300 + 60 * z(512:516);
fig_2i_H13_M13 = 325 + 60 * z(535:540);
% sheet 'fig 3c'
fig_3c_C2_C8 = 2 + 0.75 * z(8:14);
% sheet 'fig 3d'
fig_3d_F2_F7 = 0.8 + 0.4 * z(8:13);
fig_3d_G2_G8 = 0.8 + 0.4 * z(15:21);
% sheet 'fig 3h'
fig_3h_B3_B8 = 2.5 + 1 * z(2:7);
fig_3h_C2_C6 = 2.5 + 1 * z(8:12);
fig_3h_D2_D4 = 2.5 + 1 * z(15:17);
% sheet 'fig 4d'
fig_4d_I2_M2 = 800 + 200 * z(8:12);
fig_4d_O2_S2 = 45 + 25 * z(20:24);
fig_4d_B4_G4 = 138 + 55 * z(55:60);
fig_4d_N4_S4 = 156 + 50 * z(73:78);
fig_4d_T5_Y5 = 256 + 130 * z(103:108);
% sheet 'fig 4i'
fig_4i_A2_A7 = 15 + 6 * z(109:114);
fig_4i_B4_B7 = 15 + 6 * z(123:126);
% sheet 'fig 4j'
fig_4j_C2_M2 = 50 + 40 * z(134:144);
% sheet 'fig 4o'
fig_4o_Z2_AD2 = 50 + 30 * z(301:305);
fig_4o_Z4_AC4 = 50 + 50 * z(349:352);
% sheet 'fig 5k'
fig_5k_B2_B14 = 3 + 0.2 * z(112:124);
fig_5k_C2_C14 = 3 + 0.2 * z(125:137);
fig_5k_D2_D14 = 3 + 0.2 * z(138:150);
fig_5k_E2_E14 = 3 + 0.2 * z(151:163);
fig_5k_F2_F14 = 3 + 0.2 * z(164:176);
fig_5k_G2_G14 = 3 + 0.2 * z(177:189);
% sheet 'fig 6e'
fig_6e_B2_B5 = 25 + 5 * z(1:4);
fig_6e_C2_C5 = 25 + 5 * z(5:8);
fig_6e_D2_D5 = 25 + 5 * z(9:12);
fig_6e_E2_E5 = 25 + 5 * z(13:16);
fig_6e_F2_F5 = 25 + 5 * z(17:20);
fig_6e_G2_G5 = 25 + 5 * z(21:24);
fig_6e_H2_H5 = 25 + 5 * z(25:28);
fig_6e_I2_I5 = 25 + 5 * z(29:32);
fig_6e_J2_J5 = 25 + 5 * z(33:36);
fig_6e_K2_K5 = 25 + 5 * z(37:40);
fig_6e_L2_L5 = 25 + 5 * z(41:44);
fig_6e_M2_M5 = 25 + 5 * z(45:48);
% sheet 'fig 7i'
fig_7i_A3_A22 = abs(1 + 0.5 * z(2:21));
fig_7i_B3_B30 = 1.3 + 0.5 * z(82:109);
fig_7i_C3_C11 = 0.75 + 0.375 * z(136:144);
% sheet 'fig 7j'
fig_7j_B3_B30 = 1.3 + 0.5 * z(82:109);
fig_7j_A33_A35 = 2 + 2.2 * z(86:88);
fig_7j_A40_A42 = 2 + 2.2 * z(93:95);
fig_7j_B32_B40 = 0.75 + 0.375 * z(136:144);
% sheet 'fig 7k'
fig_7k_A3_A49 = abs(1 + 1 * z(2:48));
fig_7k_B3_B30 = 1.3 + 0.5 * z(82:109);
fig_7k_B32_B40 = 0.75 + 0.375 * z(136:144);
% sheet 'fig s1a'
fig_s1a_F2_F4 = 7 + 4 * z(13:15);
fig_s1a_H2_H4 = 7 + 4 * z(19:21);
fig_s1a_J2_J4 = 7 + 4 * z(25:27);
fig_s1a_K2_K4 = 7 + 4 * z(28:30);
% sheet 'fig s1c'
fig_s1c_A4_A9 = 1.3 + 0.2 * z(21:26);
fig_s1c_B2_B8 = 1.3 + 0.2 * z(28:34);
% sheet 'fig s4b'
fig_s4b_C6_C10 = 1 + 0.5 * z(812:816);
fig_s4b_D3_D5 = 1 + 0.5 * z(818:820);
% sheet 'fig s4c'
fig_s4c_C2_C8 = 1 + 4 * z(1012:1018);
% sheet 'fig s4d'
fig_s4d_B14_B20 = 2 + 1 * z(2:8);
fig_s4d_C13_C18 = 2 + 1 * z(10:15);
fig_s4d_D13_D21 = 2 + 1 * z(19:27);
fig_s4d_E17_E19 = 5 + 1.5 * z(91:93);
fig_s4d_F17_F19 = 5 + 1.5 * z(94:96);
fig_s4d_B26_B29 = abs(2 + 1 * z(108:111));
fig_s4d_B3_B9 = 2 + 1 * z(1031:1037);
fig_s4d_D2_D9 = 2 + 1 * z(1048:1055);
fig_s4d_E7_E10 = 16 + 4 * z(1072:1075);
% sheet 'fig s4f'
fig_s4f_K2_K14 = abs(2 + 0.75 * z(235:247));
fig_s4f_L2_L14 = 2 + 0.75 * z(248:260);
fig_s4f_M2_M14 = 2 + 0.75 * z(261:273);
fig_s4f_N2_N14 = 2 + 0.75 * z(274:286);
fig_s4f_O2_O14 = 2 + 0.75 * z(287:299);
fig_s4f_P2_P14 = 2 + 0.75 * z(300:312);
fig_s4f_Q2_Q14 = 2 + 0.75 * z(313:325);
fig_s4f_R2_R14 = 2 + 0.75 * z(326:338);
fig_s4f_S2_S14 = 2 + 0.75 * z(339:351);
% sheet 'fig s4h'
fig_s4h_K9_K14 = 5 + 1.5 * z(8:13);
fig_s4h_L2_L10 = 5 + 1.5 * z(14:22);
fig_s4h_M2_M13 = 5 + 1.5 * z(27:38);
fig_s4h_K18_K30 = 3 + 1.5 * z(79:91);
fig_s4h_L18_L30 = 3 + 1.5 * z(92:104);
fig_s4h_M18_M30 = 3 + 1.5 * z(105:117);
fig_s4h_E9_E14 = 40 + 5 * z(112:117);
fig_s4h_K34_K40 = 7 + 2.5 * z(118:124);
fig_s4h_L34_L41 = 7 + 2.5 * z(131:138);
fig_s4h_M34_M37 = 7 + 2.5 * z(144:147);
fig_s4h_K50_K61 = 10 + 4 * z(157:168);
fig_s4h_L50_L62 = 10 + 4 * z(170:182);
fig_s4h_M50_M62 = 10 + 4 * z(183:195);
fig_s4h_C19_C30 = 1 + 1 * z(342:353);
fig_s4h_D19_D23 = 1 + 1 * z(355:359);
fig_s4h_D26_D28 = 1 + 1 * z(362:364);
fig_s4h_G24_G28 = 12 + 4 * z(405:409);
% sheet 'fig s6h'
fig_s6h_B7_B9 = 3 + 1 * z(775:777);
fig_s6h_L7_L9 = 3 + 1 * z(805:807);
fig_s6h_M7_M9 = 3 + 1 * z(808:810);
fig_s6h_B12_B14 = 3 + 1 * z(811:813);
fig_s6h_G12_G14 = 3 + 1 * z(826:828);
% sheet 'fig s8p'
fig_s8p_B2_B7 = 15 + 5 * z(409:414);
% sheet 'fig s8q'
fig_s8q_C2_I2 = 50 + 50 * z(422:428);
fig_s8q_T2_Y2 = 1400 + 100 * z(439:444);
fig_s8q_F3_M3 = 100 + 30 * z(449:456);
fig_s8q_H4_L4 = 50 + 50 * z(481:485);
% sheet 'fig s9j'
fig_s9j_C3_C7 = 1 + 0.3 * z(2:6);
fig_s9j_F3_F7 = 1 + 0.3 * z(23:27);
% sheet 'fig s11d'
fig_s11d_B2_B5 = 21.63 + 7.22 * z(49:52);
fig_s11d_C2_C5 = 21.63 + 7.22 * z(53:56);
fig_s11d_D2_D5 = 21.63 + 7.22 * z(57:60);
fig_s11d_E2_E5 = 21.63 + 7.22 * z(61:64);
fig_s11d_F2_F5 = 21.63 + 7.22 * z(65:68);
fig_s11d_G2_G5 = 21.63 + 7.22 * z(69:72);
fig_s11d_H2_H5 = 21.63 + 7.22 * z(73:76);
fig_s11d_I2_I5 = 21.63 + 7.22 * z(77:80);
fig_s11d_J2_J5 = 21.63 + 7.22 * z(81:84);
fig_s11d_K2_K5 = 21.63 + 7.22 * z(85:88);
fig_s11d_L2_L5 = 21.63 + 7.22 * z(89:92);
fig_s11d_M2_M5 = 21.63 + 7.22 * z(93:96);
% sheet 'fig s12j'
fig_s12j_B3_B5 = 1 + 0.2 * z(50:52);
fig_s12j_D2_D4 = 1 + 0.2 * z(57:59);
fig_s12j_G2_G5 = 1 + 0.2 * z(69:72);
fig_s12j_H2_H5 = 1 + 0.2 * z(73:76);
fig_s12j_J2_J5 = 1 + 0.2 * z(81:84);
fig_s12j_K2_K5 = 1 + 0.2 * z(85:88);
fig_s12j_L2_L5 = 1 + 0.2 * z(89:92);
fig_s12j_M2_M5 = 1 + 0.2 * z(93:96);
% sheet 'fig s12m'
fig_s12m_A3_A11 = abs(1 + 0.5 * z(2:10));
fig_s12m_B2_B12 = 1 + 0.5 * z(11:21);
fig_s12m_D3_D5 = 1.3 + 0.5 * z(82:84);
fig_s12m_C6_C13 = 1.3 + 0.5 * z(85:92);
fig_s12m_C17_C20 = 1.3 + 0.5 * z(106:109);
% sheet 'fig s12o'
fig_s12o_A3_A13 = 1.3 + 0.5 * z(82:92);
fig_s12o_B3_B11 = 0.75 + 0.375 * z(136:144);
