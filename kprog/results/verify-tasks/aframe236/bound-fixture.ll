@cells = external global [100 x i64]
define void @f() {
entry:
 %p0 = getelementptr [100 x i64], ptr @cells, i64 0, i64 0
 %v0 = load volatile i64, ptr %p0
 %p1 = getelementptr [100 x i64], ptr @cells, i64 0, i64 1
 %v1 = load volatile i64, ptr %p1
 %p2 = getelementptr [100 x i64], ptr @cells, i64 0, i64 2
 %v2 = load volatile i64, ptr %p2
 %p3 = getelementptr [100 x i64], ptr @cells, i64 0, i64 3
 %v3 = load volatile i64, ptr %p3
 %p4 = getelementptr [100 x i64], ptr @cells, i64 0, i64 4
 %v4 = load volatile i64, ptr %p4
 %p5 = getelementptr [100 x i64], ptr @cells, i64 0, i64 5
 %v5 = load volatile i64, ptr %p5
 %p6 = getelementptr [100 x i64], ptr @cells, i64 0, i64 6
 %v6 = load volatile i64, ptr %p6
 %p7 = getelementptr [100 x i64], ptr @cells, i64 0, i64 7
 %v7 = load volatile i64, ptr %p7
 %p8 = getelementptr [100 x i64], ptr @cells, i64 0, i64 8
 %v8 = load volatile i64, ptr %p8
 %p9 = getelementptr [100 x i64], ptr @cells, i64 0, i64 9
 %v9 = load volatile i64, ptr %p9
 %p10 = getelementptr [100 x i64], ptr @cells, i64 0, i64 10
 %v10 = load volatile i64, ptr %p10
 %p11 = getelementptr [100 x i64], ptr @cells, i64 0, i64 11
 %v11 = load volatile i64, ptr %p11
 %p12 = getelementptr [100 x i64], ptr @cells, i64 0, i64 12
 %v12 = load volatile i64, ptr %p12
 %p13 = getelementptr [100 x i64], ptr @cells, i64 0, i64 13
 %v13 = load volatile i64, ptr %p13
 %p14 = getelementptr [100 x i64], ptr @cells, i64 0, i64 14
 %v14 = load volatile i64, ptr %p14
 %p15 = getelementptr [100 x i64], ptr @cells, i64 0, i64 15
 %v15 = load volatile i64, ptr %p15
 %p16 = getelementptr [100 x i64], ptr @cells, i64 0, i64 16
 %v16 = load volatile i64, ptr %p16
 %p17 = getelementptr [100 x i64], ptr @cells, i64 0, i64 17
 %v17 = load volatile i64, ptr %p17
 %p18 = getelementptr [100 x i64], ptr @cells, i64 0, i64 18
 %v18 = load volatile i64, ptr %p18
 %p19 = getelementptr [100 x i64], ptr @cells, i64 0, i64 19
 %v19 = load volatile i64, ptr %p19
 %p20 = getelementptr [100 x i64], ptr @cells, i64 0, i64 20
 %v20 = load volatile i64, ptr %p20
 %p21 = getelementptr [100 x i64], ptr @cells, i64 0, i64 21
 %v21 = load volatile i64, ptr %p21
 %p22 = getelementptr [100 x i64], ptr @cells, i64 0, i64 22
 %v22 = load volatile i64, ptr %p22
 %p23 = getelementptr [100 x i64], ptr @cells, i64 0, i64 23
 %v23 = load volatile i64, ptr %p23
 %p24 = getelementptr [100 x i64], ptr @cells, i64 0, i64 24
 %v24 = load volatile i64, ptr %p24
 %p25 = getelementptr [100 x i64], ptr @cells, i64 0, i64 25
 %v25 = load volatile i64, ptr %p25
 %p26 = getelementptr [100 x i64], ptr @cells, i64 0, i64 26
 %v26 = load volatile i64, ptr %p26
 %p27 = getelementptr [100 x i64], ptr @cells, i64 0, i64 27
 %v27 = load volatile i64, ptr %p27
 %p28 = getelementptr [100 x i64], ptr @cells, i64 0, i64 28
 %v28 = load volatile i64, ptr %p28
 %p29 = getelementptr [100 x i64], ptr @cells, i64 0, i64 29
 %v29 = load volatile i64, ptr %p29
 %p30 = getelementptr [100 x i64], ptr @cells, i64 0, i64 30
 %v30 = load volatile i64, ptr %p30
 %p31 = getelementptr [100 x i64], ptr @cells, i64 0, i64 31
 %v31 = load volatile i64, ptr %p31
 %p32 = getelementptr [100 x i64], ptr @cells, i64 0, i64 32
 %v32 = load volatile i64, ptr %p32
 %p33 = getelementptr [100 x i64], ptr @cells, i64 0, i64 33
 %v33 = load volatile i64, ptr %p33
 %p34 = getelementptr [100 x i64], ptr @cells, i64 0, i64 34
 %v34 = load volatile i64, ptr %p34
 %p35 = getelementptr [100 x i64], ptr @cells, i64 0, i64 35
 %v35 = load volatile i64, ptr %p35
 %p36 = getelementptr [100 x i64], ptr @cells, i64 0, i64 36
 %v36 = load volatile i64, ptr %p36
 %p37 = getelementptr [100 x i64], ptr @cells, i64 0, i64 37
 %v37 = load volatile i64, ptr %p37
 %p38 = getelementptr [100 x i64], ptr @cells, i64 0, i64 38
 %v38 = load volatile i64, ptr %p38
 %p39 = getelementptr [100 x i64], ptr @cells, i64 0, i64 39
 %v39 = load volatile i64, ptr %p39
 %p40 = getelementptr [100 x i64], ptr @cells, i64 0, i64 40
 %v40 = load volatile i64, ptr %p40
 %p41 = getelementptr [100 x i64], ptr @cells, i64 0, i64 41
 %v41 = load volatile i64, ptr %p41
 %p42 = getelementptr [100 x i64], ptr @cells, i64 0, i64 42
 %v42 = load volatile i64, ptr %p42
 %p43 = getelementptr [100 x i64], ptr @cells, i64 0, i64 43
 %v43 = load volatile i64, ptr %p43
 %p44 = getelementptr [100 x i64], ptr @cells, i64 0, i64 44
 %v44 = load volatile i64, ptr %p44
 %p45 = getelementptr [100 x i64], ptr @cells, i64 0, i64 45
 %v45 = load volatile i64, ptr %p45
 %p46 = getelementptr [100 x i64], ptr @cells, i64 0, i64 46
 %v46 = load volatile i64, ptr %p46
 %p47 = getelementptr [100 x i64], ptr @cells, i64 0, i64 47
 %v47 = load volatile i64, ptr %p47
 %p48 = getelementptr [100 x i64], ptr @cells, i64 0, i64 48
 %v48 = load volatile i64, ptr %p48
 %p49 = getelementptr [100 x i64], ptr @cells, i64 0, i64 49
 %v49 = load volatile i64, ptr %p49
 %p50 = getelementptr [100 x i64], ptr @cells, i64 0, i64 50
 %v50 = load volatile i64, ptr %p50
 %p51 = getelementptr [100 x i64], ptr @cells, i64 0, i64 51
 %v51 = load volatile i64, ptr %p51
 %p52 = getelementptr [100 x i64], ptr @cells, i64 0, i64 52
 %v52 = load volatile i64, ptr %p52
 %p53 = getelementptr [100 x i64], ptr @cells, i64 0, i64 53
 %v53 = load volatile i64, ptr %p53
 %p54 = getelementptr [100 x i64], ptr @cells, i64 0, i64 54
 %v54 = load volatile i64, ptr %p54
 %p55 = getelementptr [100 x i64], ptr @cells, i64 0, i64 55
 %v55 = load volatile i64, ptr %p55
 %p56 = getelementptr [100 x i64], ptr @cells, i64 0, i64 56
 %v56 = load volatile i64, ptr %p56
 %p57 = getelementptr [100 x i64], ptr @cells, i64 0, i64 57
 %v57 = load volatile i64, ptr %p57
 %p58 = getelementptr [100 x i64], ptr @cells, i64 0, i64 58
 %v58 = load volatile i64, ptr %p58
 %p59 = getelementptr [100 x i64], ptr @cells, i64 0, i64 59
 %v59 = load volatile i64, ptr %p59
 %p60 = getelementptr [100 x i64], ptr @cells, i64 0, i64 60
 %v60 = load volatile i64, ptr %p60
 %p61 = getelementptr [100 x i64], ptr @cells, i64 0, i64 61
 %v61 = load volatile i64, ptr %p61
 %p62 = getelementptr [100 x i64], ptr @cells, i64 0, i64 62
 %v62 = load volatile i64, ptr %p62
 %p63 = getelementptr [100 x i64], ptr @cells, i64 0, i64 63
 %v63 = load volatile i64, ptr %p63
 %p64 = getelementptr [100 x i64], ptr @cells, i64 0, i64 64
 %v64 = load volatile i64, ptr %p64
 %p65 = getelementptr [100 x i64], ptr @cells, i64 0, i64 65
 %v65 = load volatile i64, ptr %p65
 %p66 = getelementptr [100 x i64], ptr @cells, i64 0, i64 66
 %v66 = load volatile i64, ptr %p66
 %p67 = getelementptr [100 x i64], ptr @cells, i64 0, i64 67
 %v67 = load volatile i64, ptr %p67
 %p68 = getelementptr [100 x i64], ptr @cells, i64 0, i64 68
 %v68 = load volatile i64, ptr %p68
 %p69 = getelementptr [100 x i64], ptr @cells, i64 0, i64 69
 %v69 = load volatile i64, ptr %p69
 %p70 = getelementptr [100 x i64], ptr @cells, i64 0, i64 70
 %v70 = load volatile i64, ptr %p70
 %p71 = getelementptr [100 x i64], ptr @cells, i64 0, i64 71
 %v71 = load volatile i64, ptr %p71
 %p72 = getelementptr [100 x i64], ptr @cells, i64 0, i64 72
 %v72 = load volatile i64, ptr %p72
 %p73 = getelementptr [100 x i64], ptr @cells, i64 0, i64 73
 %v73 = load volatile i64, ptr %p73
 %p74 = getelementptr [100 x i64], ptr @cells, i64 0, i64 74
 %v74 = load volatile i64, ptr %p74
 %p75 = getelementptr [100 x i64], ptr @cells, i64 0, i64 75
 %v75 = load volatile i64, ptr %p75
 %p76 = getelementptr [100 x i64], ptr @cells, i64 0, i64 76
 %v76 = load volatile i64, ptr %p76
 %p77 = getelementptr [100 x i64], ptr @cells, i64 0, i64 77
 %v77 = load volatile i64, ptr %p77
 %p78 = getelementptr [100 x i64], ptr @cells, i64 0, i64 78
 %v78 = load volatile i64, ptr %p78
 %p79 = getelementptr [100 x i64], ptr @cells, i64 0, i64 79
 %v79 = load volatile i64, ptr %p79
 %p80 = getelementptr [100 x i64], ptr @cells, i64 0, i64 80
 %v80 = load volatile i64, ptr %p80
 %p81 = getelementptr [100 x i64], ptr @cells, i64 0, i64 81
 %v81 = load volatile i64, ptr %p81
 %p82 = getelementptr [100 x i64], ptr @cells, i64 0, i64 82
 %v82 = load volatile i64, ptr %p82
 %p83 = getelementptr [100 x i64], ptr @cells, i64 0, i64 83
 %v83 = load volatile i64, ptr %p83
 %p84 = getelementptr [100 x i64], ptr @cells, i64 0, i64 84
 %v84 = load volatile i64, ptr %p84
 %p85 = getelementptr [100 x i64], ptr @cells, i64 0, i64 85
 %v85 = load volatile i64, ptr %p85
 %p86 = getelementptr [100 x i64], ptr @cells, i64 0, i64 86
 %v86 = load volatile i64, ptr %p86
 %p87 = getelementptr [100 x i64], ptr @cells, i64 0, i64 87
 %v87 = load volatile i64, ptr %p87
 %p88 = getelementptr [100 x i64], ptr @cells, i64 0, i64 88
 %v88 = load volatile i64, ptr %p88
 %p89 = getelementptr [100 x i64], ptr @cells, i64 0, i64 89
 %v89 = load volatile i64, ptr %p89
 %p90 = getelementptr [100 x i64], ptr @cells, i64 0, i64 90
 %v90 = load volatile i64, ptr %p90
 %p91 = getelementptr [100 x i64], ptr @cells, i64 0, i64 91
 %v91 = load volatile i64, ptr %p91
 %p92 = getelementptr [100 x i64], ptr @cells, i64 0, i64 92
 %v92 = load volatile i64, ptr %p92
 %p93 = getelementptr [100 x i64], ptr @cells, i64 0, i64 93
 %v93 = load volatile i64, ptr %p93
 %p94 = getelementptr [100 x i64], ptr @cells, i64 0, i64 94
 %v94 = load volatile i64, ptr %p94
 %p95 = getelementptr [100 x i64], ptr @cells, i64 0, i64 95
 %v95 = load volatile i64, ptr %p95
 %p96 = getelementptr [100 x i64], ptr @cells, i64 0, i64 96
 %v96 = load volatile i64, ptr %p96
 %p97 = getelementptr [100 x i64], ptr @cells, i64 0, i64 97
 %v97 = load volatile i64, ptr %p97
 %p98 = getelementptr [100 x i64], ptr @cells, i64 0, i64 98
 %v98 = load volatile i64, ptr %p98
 %p99 = getelementptr [100 x i64], ptr @cells, i64 0, i64 99
 %v99 = load volatile i64, ptr %p99
 store volatile i64 %v0, ptr %p0
 store volatile i64 %v1, ptr %p1
 store volatile i64 %v2, ptr %p2
 store volatile i64 %v3, ptr %p3
 store volatile i64 %v4, ptr %p4
 store volatile i64 %v5, ptr %p5
 store volatile i64 %v6, ptr %p6
 store volatile i64 %v7, ptr %p7
 store volatile i64 %v8, ptr %p8
 store volatile i64 %v9, ptr %p9
 store volatile i64 %v10, ptr %p10
 store volatile i64 %v11, ptr %p11
 store volatile i64 %v12, ptr %p12
 store volatile i64 %v13, ptr %p13
 store volatile i64 %v14, ptr %p14
 store volatile i64 %v15, ptr %p15
 store volatile i64 %v16, ptr %p16
 store volatile i64 %v17, ptr %p17
 store volatile i64 %v18, ptr %p18
 store volatile i64 %v19, ptr %p19
 store volatile i64 %v20, ptr %p20
 store volatile i64 %v21, ptr %p21
 store volatile i64 %v22, ptr %p22
 store volatile i64 %v23, ptr %p23
 store volatile i64 %v24, ptr %p24
 store volatile i64 %v25, ptr %p25
 store volatile i64 %v26, ptr %p26
 store volatile i64 %v27, ptr %p27
 store volatile i64 %v28, ptr %p28
 store volatile i64 %v29, ptr %p29
 store volatile i64 %v30, ptr %p30
 store volatile i64 %v31, ptr %p31
 store volatile i64 %v32, ptr %p32
 store volatile i64 %v33, ptr %p33
 store volatile i64 %v34, ptr %p34
 store volatile i64 %v35, ptr %p35
 store volatile i64 %v36, ptr %p36
 store volatile i64 %v37, ptr %p37
 store volatile i64 %v38, ptr %p38
 store volatile i64 %v39, ptr %p39
 store volatile i64 %v40, ptr %p40
 store volatile i64 %v41, ptr %p41
 store volatile i64 %v42, ptr %p42
 store volatile i64 %v43, ptr %p43
 store volatile i64 %v44, ptr %p44
 store volatile i64 %v45, ptr %p45
 store volatile i64 %v46, ptr %p46
 store volatile i64 %v47, ptr %p47
 store volatile i64 %v48, ptr %p48
 store volatile i64 %v49, ptr %p49
 store volatile i64 %v50, ptr %p50
 store volatile i64 %v51, ptr %p51
 store volatile i64 %v52, ptr %p52
 store volatile i64 %v53, ptr %p53
 store volatile i64 %v54, ptr %p54
 store volatile i64 %v55, ptr %p55
 store volatile i64 %v56, ptr %p56
 store volatile i64 %v57, ptr %p57
 store volatile i64 %v58, ptr %p58
 store volatile i64 %v59, ptr %p59
 store volatile i64 %v60, ptr %p60
 store volatile i64 %v61, ptr %p61
 store volatile i64 %v62, ptr %p62
 store volatile i64 %v63, ptr %p63
 store volatile i64 %v64, ptr %p64
 store volatile i64 %v65, ptr %p65
 store volatile i64 %v66, ptr %p66
 store volatile i64 %v67, ptr %p67
 store volatile i64 %v68, ptr %p68
 store volatile i64 %v69, ptr %p69
 store volatile i64 %v70, ptr %p70
 store volatile i64 %v71, ptr %p71
 store volatile i64 %v72, ptr %p72
 store volatile i64 %v73, ptr %p73
 store volatile i64 %v74, ptr %p74
 store volatile i64 %v75, ptr %p75
 store volatile i64 %v76, ptr %p76
 store volatile i64 %v77, ptr %p77
 store volatile i64 %v78, ptr %p78
 store volatile i64 %v79, ptr %p79
 store volatile i64 %v80, ptr %p80
 store volatile i64 %v81, ptr %p81
 store volatile i64 %v82, ptr %p82
 store volatile i64 %v83, ptr %p83
 store volatile i64 %v84, ptr %p84
 store volatile i64 %v85, ptr %p85
 store volatile i64 %v86, ptr %p86
 store volatile i64 %v87, ptr %p87
 store volatile i64 %v88, ptr %p88
 store volatile i64 %v89, ptr %p89
 store volatile i64 %v90, ptr %p90
 store volatile i64 %v91, ptr %p91
 store volatile i64 %v92, ptr %p92
 store volatile i64 %v93, ptr %p93
 store volatile i64 %v94, ptr %p94
 store volatile i64 %v95, ptr %p95
 store volatile i64 %v96, ptr %p96
 store volatile i64 %v97, ptr %p97
 store volatile i64 %v98, ptr %p98
 store volatile i64 %v99, ptr %p99
 ret void
}
