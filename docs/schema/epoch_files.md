# Raw DataLink files for the Step 1 test sources (generated; do not edit)

## 1006730820831295616_EPOCH_ASTROMETRY.zip

Files in zip: ['EPOCH_ASTROMETRY_Gaia_DR4_1006730820831295616.xml']

### EPOCH_ASTROMETRY_Gaia_DR4_1006730820831295616.xml: 85 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| transit_id | long |  | () |  | Transit Identifier | 92558807951479259 |
| agis_source_excess_noise | float |  | () | mas | the unscaled AGIS Source Excess Noise | 5.900891 |
| obs_time_tcb | long | * | var [10] | ns | effective observing time as TCB | [265310414347688210 265310425045878581 265310429118267287  265310433978296790 26 |
| obs_time_bary_corr | float |  | () | ns | barycentric correction to obsTimeTcb | -3.529895e+11 |
| scan_pos_angle | double | * | var [10] | deg | Position angle of the scan | [-56.678091 -56.678558 -56.678735 -56.678947 -56.679193 -56.679371  -56.679583 - |
| zeta | float |  | () | deg | across-scan field angle zeta of the reference point (ra0, dec0) | 0.21032748 |
| parallax_factor_al | float |  | () |  | Parallax factor AL | 0.14652115 |
| parallax_factor_ac | float |  | () |  | Parallax factor AC | 0.71701103 |
| colour_factor_al | float | * | var [10] |  | colour factor AL | [-4.136204  6.480637  6.169624  4.703225  4.408342  2.746652  1.43935   1.159529 |
| colour_factor_ac | float | * | var [10] |  | colour factor AC | [10.24178   5.426612  5.34549   4.822431  5.353177  4.423636  4.85385   3.914265 |
| nu_eff_used_in_astrometry | float |  | () | 1 / um | colour (i.e. effective wavenumber) used in AGIS (and in IPD) | 1.3940042 |
| nu_eff_error | float |  | () | 1 / um | standard error of nuEffUsedInAstrometry | 0.00015017988 |
| centroid_pos_al | double | * | var [10] | mas | Local plane coordinate (w) of image centroid AL | [-136.617907 -137.270521 -137.250349 -137.140652 -137.109694 -137.319323  -137.2 |
| centroid_pos_ac | double | * | var [0] | mas | Local plane coordinate (z) of image centroid AC | [] |
| calculated_pos_ac | double | * | var [10] | mas | Calculated Local plane coordinate (z) | [280.145386 280.233445 280.228471 280.22917  280.211778 280.216961  280.208014 2 |
| centroid_pos_error_al | float | * | var [10] | mas | standard error of centroidPosAl | [0.098538 0.082507 0.066574 0.07967  0.082009 0.064819 0.063355 0.071125  0.0631 |
| centroid_pos_error_ac | float | * | var [0] | mas | standard error of centroidPosAc | [] |
| used_by_agis_al | boolean | * | var [10] |  | whether the CCD transit was used in AL by AGIS-DR4 | [False  True  True  True  True  True  True  True  True  True] |
| used_by_agis_ac | boolean | * | var [10] |  | whether the CCD transit was used in AC by AGIS-DR4 | [False False False False False False False False False False] |
| transit_acq_flags | short |  | () |  | Transit-level information on the on-board acquisition | 8512 |
| transit_proc_flags | short |  | () |  | Transit-level information on the processing results | 8756 |
| ccd_proc_flags | short | * | var [10] |  | CCD-level information on the processing results | [ 832 8192    0    0    0    0    0    0    0    0] |
| multipeak | boolean |  | () |  | True if the AstroElementary is multipeak; false otherwise | False |
| blended | boolean |  | () |  | True if the peak for this source is also matched to another source | False |
| ipd_error_al | float | * | var [10] | mas | standard error of IDU IPD centroid AL | [0.098542 0.061825 0.050998 0.049846 0.061638 0.051157 0.049853 0.048626  0.0479 |
| ipd_error_ac | float | * | var [10] | mas | standard error of IDU IPD centroid AC (NaN for 1d windows) | [0.298324 0.249261 0.202564 0.213244 0.264002 0.225282 0.229919 0.231552  0.2332 |
| g_mag | float |  | () | mag | G Magnitude, either from CU5 or from on-board estimate | 11.990702 |
| g_class | short |  | () |  | Window class used in SM, AF and XP | 1 |
| gates | short | * | var [10] |  | Gate information for all CCDs | [12 12  0  0 12  0  0  0  0  0] |
| source_dist_to_last_ci | float | * | var [10] | pix | source distance to last charge injection | [        nan 1901.859497 1160.520508  414.605469 1669.421753  925.684448   179.5 |
| ac_rate | float |  | () | pix / s | AstroElementary AC rates for the transit time | 0.23207815 |
| sub_pixel_coord | float | * | var [10] | pix | Subpixel coordinate AL | [0.806732 0.226196 0.885773 0.970673 0.788483 0.049652 0.91803  0.773712  0.6614 |
| mu | float | * | var [10] | pix | Ac coordinate of the image (or window centre) on a CCD | [472. 476. 477. 478. 479. 480. 481. 482. 483. 485.] |

## 1006730820831295616_EPOCH_FLAGS_NSS.zip

Files in zip: ['EPOCH_FLAGS_NSS_Gaia_DR4_1006730820831295616.xml']

### EPOCH_FLAGS_NSS_Gaia_DR4_1006730820831295616.xml: 182 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| source_id_secondary | long |  | () |  | Source Identifier for the secondary source | 0 |
| solution_type | char | * | var [1] |  | NSS model adopted | SB1 |
| transit_id | long |  | () |  | Transit Identifier | 17223227886424338 |
| al_ccd_used | boolean | * | var [0, 10] |  | CCD AL measurement used in transit average | [] |
| al_used | boolean |  | () |  | AL transit astrometry used | False |
| g_used | boolean |  | () |  | G transit photometry used | False |
| bp_used | boolean |  | () |  | BP transit photometry used | False |
| rp_used | boolean |  | () |  | RP transit photometry used | False |
| rv_used | boolean |  | () |  | Transit radial velocity used | True |

## 4318465066420528000_EPOCH_ASTROMETRY.zip

Files in zip: ['EPOCH_ASTROMETRY_Gaia_DR4_4318465066420528000.xml']

### EPOCH_ASTROMETRY_Gaia_DR4_4318465066420528000.xml: 77 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| transit_id | long |  | () |  | Transit Identifier | 120150603084362450 |
| agis_source_excess_noise | float |  | () | mas | the unscaled AGIS Source Excess Noise | 6.5829444 |
| obs_time_tcb | long | * | var [10] | ns | effective observing time as TCB | [308422594827787988 308422606447530620 308422610800148314  308422615660157732 30 |
| obs_time_bary_corr | float |  | () | ns | barycentric correction to obsTimeTcb | 8.931089e+10 |
| scan_pos_angle | double | * | var [10] | deg | Position angle of the scan | [40.015069 40.014884 40.014814 40.014737 40.014651 40.014574 40.014497  40.01441 |
| zeta | float |  | () | deg | across-scan field angle zeta of the reference point (ra0, dec0) | -0.37100822 |
| parallax_factor_al | float |  | () |  | Parallax factor AL | -0.69509 |
| parallax_factor_ac | float |  | () |  | Parallax factor AC | 0.70762116 |
| colour_factor_al | float | * | var [10] |  | colour factor AL | [10.420065  3.226692  3.600383  3.629045  3.291867  2.735488  1.440252   1.43834 |
| colour_factor_ac | float | * | var [10] |  | colour factor AC | [2.047966 1.878203 2.205973 2.058534 1.317193 1.724145 1.003867 0.615821  1.0984 |
| nu_eff_used_in_astrometry | float |  | () | 1 / um | colour (i.e. effective wavenumber) used in AGIS (and in IPD) | 1.4779434 |
| nu_eff_error | float |  | () | 1 / um | standard error of nuEffUsedInAstrometry | 0.00016405551 |
| centroid_pos_al | double | * | var [10] | mas | Local plane coordinate (w) of image centroid AL | [-312.666364 -311.93753  -311.889313 -311.973195 -311.923938 -311.861639  -311.8 |
| centroid_pos_ac | double | * | var [0] | mas | Local plane coordinate (z) of image centroid AC | [] |
| calculated_pos_ac | double | * | var [10] | mas | Calculated Local plane coordinate (z) | [-162.767081 -162.813158 -162.788075 -162.77997  -162.844381 -162.768488  -162.7 |
| centroid_pos_error_al | float | * | var [10] | mas | standard error of centroidPosAl | [0.112403 0.141363 0.078989 0.078841 0.091375 0.083543 0.089166 0.098175  0.0853 |
| centroid_pos_error_ac | float | * | var [0] | mas | standard error of centroidPosAc | [] |
| used_by_agis_al | boolean | * | var [10] |  | whether the CCD transit was used in AL by AGIS-DR4 | [False  True  True  True  True  True  True  True  True  True] |
| used_by_agis_ac | boolean | * | var [10] |  | whether the CCD transit was used in AC by AGIS-DR4 | [False False False False False False False False False False] |
| transit_acq_flags | short |  | () |  | Transit-level information on the on-board acquisition | 8256 |
| transit_proc_flags | short |  | () |  | Transit-level information on the processing results | 8756 |
| ccd_proc_flags | short | * | var [10] |  | CCD-level information on the processing results | [ 832 8192    0    0    0    0    0    0    0    0] |
| multipeak | boolean |  | () |  | True if the AstroElementary is multipeak; false otherwise | False |
| blended | boolean |  | () |  | True if the peak for this source is also matched to another source | False |
| ipd_error_al | float | * | var [10] | mas | standard error of IDU IPD centroid AL | [0.112414 0.098773 0.062225 0.053104 0.069654 0.066185 0.066594 0.071075  0.0723 |
| ipd_error_ac | float | * | var [10] | mas | standard error of IDU IPD centroid AC (NaN for 1d windows) | [0.333688 0.369442 0.262658 0.258967 0.321792 0.319684 0.311107 0.30682  0.30672 |
| g_mag | float |  | () | mag | G Magnitude, either from CU5 or from on-board estimate | 11.231088 |
| g_class | short |  | () |  | Window class used in SM, AF and XP | 1 |
| gates | short | * | var [10] |  | Gate information for all CCDs | [12 10 11 11 10 10 10 10 10 10] |
| source_dist_to_last_ci | float | * | var [10] | pix | source distance to last charge injection | [        nan  594.993042 1853.791748 1108.856201  363.680359 1618.6427   873.474 |
| ac_rate | float |  | () | pix / s | AstroElementary AC rates for the transit time | 0.9081576 |
| sub_pixel_coord | float | * | var [10] | pix | Subpixel coordinate AL | [0.267487 0.36731  0.160156 0.224609 0.054596 0.016937 0.849091 0.736908  0.6096 |
| mu | float | * | var [10] | pix | Ac coordinate of the image (or window centre) on a CCD | [712. 722. 727. 732. 736. 741. 745. 750. 754. 759.] |

## 4318465066420528000_EPOCH_FLAGS_NSS.zip

Files in zip: ['EPOCH_FLAGS_NSS_Gaia_DR4_4318465066420528000.xml']

### EPOCH_FLAGS_NSS_Gaia_DR4_4318465066420528000.xml: 55 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| source_id_secondary | long |  | () |  | Source Identifier for the secondary source | 0 |
| solution_type | char | * | var [1] |  | NSS model adopted | AstroSpectroSB1 |
| transit_id | long |  | () |  | Transit Identifier | 22150086612000799 |
| al_ccd_used | boolean | * | var [10] |  | CCD AL measurement used in transit average | [False  True  True  True False  True  True False False False] |
| al_used | boolean |  | () |  | AL transit astrometry used | True |
| g_used | boolean |  | () |  | G transit photometry used | False |
| bp_used | boolean |  | () |  | BP transit photometry used | False |
| rp_used | boolean |  | () |  | RP transit photometry used | False |
| rv_used | boolean |  | () |  | Transit radial velocity used | False |

## 5393768368684712576_EPOCH_ASTROMETRY.zip

Files in zip: ['EPOCH_ASTROMETRY_Gaia_DR4_5393768368684712576.xml']

### EPOCH_ASTROMETRY_Gaia_DR4_5393768368684712576.xml: 153 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| transit_id | long |  | () |  | Transit Identifier | 115650569390179715 |
| agis_source_excess_noise | float |  | () | mas | the unscaled AGIS Source Excess Noise | 3.8157325 |
| obs_time_tcb | long | * | var [10] | ns | effective observing time as TCB | [301391296941107785 301391303957484023 301391308561846914  301391313421927030 30 |
| obs_time_bary_corr | float |  | () | ns | barycentric correction to obsTimeTcb | -1.4641275e+11 |
| scan_pos_angle | double | * | var [10] | deg | Position angle of the scan | [3.647568 3.647755 3.647878 3.648008 3.648137 3.648266 3.648396 3.648525  3.6486 |
| zeta | float |  | () | deg | across-scan field angle zeta of the reference point (ra0, dec0) | 0.08097289 |
| parallax_factor_al | float |  | () |  | Parallax factor AL | 0.6577075 |
| parallax_factor_ac | float |  | () |  | Parallax factor AC | 0.71943754 |
| colour_factor_al | float | * | var [10] |  | colour factor AL | [-5.213182 -1.214013  0.597371  0.780612  0.707487  0.124464 -0.082982  -1.21939 |
| colour_factor_ac | float | * | var [10] |  | colour factor AC | [ 4.065001  0.957374  0.35617   0.066914  0.151361  0.263149 -0.21421   0.258694 |
| nu_eff_used_in_astrometry | float |  | () | 1 / um | colour (i.e. effective wavenumber) used in AGIS (and in IPD) | 1.5185381 |
| nu_eff_error | float |  | () | 1 / um | standard error of nuEffUsedInAstrometry | 0.00013600389 |
| centroid_pos_al | double | * | var [10] | mas | Local plane coordinate (w) of image centroid AL | [46.435438 41.848366 41.959462 41.842412 41.622759 41.947434 41.773609  41.85902 |
| centroid_pos_ac | double | * | var [0] | mas | Local plane coordinate (z) of image centroid AC | [] |
| calculated_pos_ac | double | * | var [10] | mas | Calculated Local plane coordinate (z) | [91.735702 91.716402 91.787049 91.714705 91.708153 91.651313 91.771433  91.70789 |
| centroid_pos_error_al | float | * | var [10] | mas | standard error of centroidPosAl | [0.077859 0.099255 0.095099 0.085834 0.08075  0.109784 0.091697 0.081722  0.0738 |
| centroid_pos_error_ac | float | * | var [0] | mas | standard error of centroidPosAc | [] |
| used_by_agis_al | boolean | * | var [10] |  | whether the CCD transit was used in AL by AGIS-DR4 | [False  True  True  True  True  True  True  True  True False] |
| used_by_agis_ac | boolean | * | var [10] |  | whether the CCD transit was used in AC by AGIS-DR4 | [False False False False False False False False False False] |
| transit_acq_flags | short |  | () |  | Transit-level information on the on-board acquisition | 8256 |
| transit_proc_flags | short |  | () |  | Transit-level information on the processing results | 8756 |
| ccd_proc_flags | short | * | var [10] |  | CCD-level information on the processing results | [ 832 8192  832  832  832  832  832  832  832    6] |
| multipeak | boolean |  | () |  | True if the AstroElementary is multipeak; false otherwise | False |
| blended | boolean |  | () |  | True if the peak for this source is also matched to another source | False |
| ipd_error_al | float | * | var [10] | mas | standard error of IDU IPD centroid AL | [0.077864 0.066713 0.043318 0.043842 0.041719 0.049982 0.04735  0.040545  0.0423 |
| ipd_error_ac | float | * | var [10] | mas | standard error of IDU IPD centroid AC (NaN for 1d windows) | [0.192776 0.17495  0.118813 0.139056 0.127498 0.123113 0.133397 0.128475  0.1236 |
| g_mag | float |  | () | mag | G Magnitude, either from CU5 or from on-board estimate | 10.076106 |
| g_class | short |  | () |  | Window class used in SM, AF and XP | 0 |
| gates | short | * | var [10] |  | Gate information for all CCDs | [12  9 10 10 10 10 10 10 10  0] |
| source_dist_to_last_ci | float | * | var [10] | pix | source distance to last charge injection | [        nan  509.409241 1768.364868 1023.501221  278.673706 1533.990479   788.9 |
| ac_rate | float |  | () | pix / s | AstroElementary AC rates for the transit time | -0.7748876 |
| sub_pixel_coord | float | * | var [10] | pix | Subpixel coordinate AL | [0.625336 0.795197 0.739075 0.875458 0.047943 0.364777 0.314117 0.911407  0.0383 |
| mu | float | * | var [10] | pix | Ac coordinate of the image (or window centre) on a CCD | [1416. 1412. 1408. 1404. 1400. 1397. 1393. 1389. 1385. 1381.] |

## 5393768368684712576_EPOCH_FLAGS_NSS.zip

Files in zip: ['EPOCH_FLAGS_NSS_Gaia_DR4_5393768368684712576.xml']

### EPOCH_FLAGS_NSS_Gaia_DR4_5393768368684712576.xml: 206 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| source_id_secondary | long |  | () |  | Source Identifier for the secondary source | 0 |
| solution_type | char | * | var [1] |  | NSS model adopted | Orbital |
| transit_id | long |  | () |  | Transit Identifier | 23589817011295633 |
| al_ccd_used | boolean | * | var [10] |  | CCD AL measurement used in transit average | [False  True  True  True  True  True  True False  True  True] |
| al_used | boolean |  | () |  | AL transit astrometry used | True |
| g_used | boolean |  | () |  | G transit photometry used | False |
| bp_used | boolean |  | () |  | BP transit photometry used | False |
| rp_used | boolean |  | () |  | RP transit photometry used | False |
| rv_used | boolean |  | () |  | Transit radial velocity used | False |

## 6776475124752241920_EPOCH_ASTROMETRY.zip

Files in zip: ['EPOCH_ASTROMETRY_Gaia_DR4_6776475124752241920.xml']

### EPOCH_ASTROMETRY_Gaia_DR4_6776475124752241920.xml: 65 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| transit_id | long |  | () |  | Transit Identifier | 17953104136016590 |
| agis_source_excess_noise | float |  | () | mas | the unscaled AGIS Source Excess Noise | 3.4058075 |
| obs_time_tcb | long | * | var [10] | ns | effective observing time as TCB | [148739005348439569 148739010408312248 148739015264199448  148739020124423552 14 |
| obs_time_bary_corr | float |  | () | ns | barycentric correction to obsTimeTcb | 3.4474266e+11 |
| scan_pos_angle | double | * | var [10] | deg | Position angle of the scan | [-51.906712 -51.906498 -51.906293 -51.906087 -51.905881 -51.905675  -51.90547  - |
| zeta | float |  | () | deg | across-scan field angle zeta of the reference point (ra0, dec0) | 0.34514117 |
| parallax_factor_al | float |  | () |  | Parallax factor AL | 0.18515761 |
| parallax_factor_ac | float |  | () |  | Parallax factor AC | 0.72255045 |
| colour_factor_al | float | * | var [10] |  | colour factor AL | [-5.708725 -1.504312 -3.550306 -2.91061  -1.61591  -1.481596 -3.291534  -1.09194 |
| colour_factor_ac | float | * | var [10] |  | colour factor AC | [-5.601319  8.569218  7.743951  2.16989   3.429271  0.707515  1.808424  -0.20473 |
| nu_eff_used_in_astrometry | float |  | () | 1 / um | colour (i.e. effective wavenumber) used in AGIS (and in IPD) | 1.4200783 |
| nu_eff_error | float |  | () | 1 / um | standard error of nuEffUsedInAstrometry | 0.001213891 |
| centroid_pos_al | double | * | var [10] | mas | Local plane coordinate (w) of image centroid AL | [124.833566 126.303109 126.255941 126.556661 125.719617 126.094476  126.078793 1 |
| centroid_pos_ac | double | * | var [0] | mas | Local plane coordinate (z) of image centroid AC | [] |
| calculated_pos_ac | double | * | var [10] | mas | Calculated Local plane coordinate (z) | [-49.853654 -49.838004 -49.834392 -49.835002 -49.829571 -49.855564  -49.853308 - |
| centroid_pos_error_al | float | * | var [10] | mas | standard error of centroidPosAl | [0.125748 1.038763 0.229102 0.553578 0.483497 0.25667  0.387038 0.357162  0.3285 |
| centroid_pos_error_ac | float | * | var [0] | mas | standard error of centroidPosAc | [] |
| used_by_agis_al | boolean | * | var [10] |  | whether the CCD transit was used in AL by AGIS-DR4 | [False False False False False False False False False False] |
| used_by_agis_ac | boolean | * | var [10] |  | whether the CCD transit was used in AC by AGIS-DR4 | [False False False False False False False False False False] |
| transit_acq_flags | short |  | () |  | Transit-level information on the on-board acquisition | 8384 |
| transit_proc_flags | short |  | () |  | Transit-level information on the processing results | 8756 |
| ccd_proc_flags | short | * | var [10] |  | CCD-level information on the processing results | [ 832 8192    0    0    0    0    0  528    0    0] |
| multipeak | boolean |  | () |  | True if the AstroElementary is multipeak; false otherwise | False |
| blended | boolean |  | () |  | True if the peak for this source is also matched to another source | False |
| ipd_error_al | float | * | var [10] | mas | standard error of IDU IPD centroid AL | [0.125759 0.070465 0.069377 0.068695 0.066939 0.066419 0.065965 0.065957  0.0667 |
| ipd_error_ac | float | * | var [10] | mas | standard error of IDU IPD centroid AC (NaN for 1d windows) | [0.339417 0.231019 0.193711 0.202839 0.203366 0.204367 0.20719  0.21045  0.21334 |
| g_mag | float |  | () | mag | G Magnitude, either from CU5 or from on-board estimate | 12.049267 |
| g_class | short |  | () |  | Window class used in SM, AF and XP | 1 |
| gates | short | * | var [10] |  | Gate information for all CCDs | [12  0  0  0  0  0  0  0  0  0] |
| source_dist_to_last_ci | float | * | var [10] | pix | source distance to last charge injection | [        nan  472.040222 1730.910278  985.193176  239.218933 1495.4823   750.430 |
| ac_rate | float |  | () | pix / s | AstroElementary AC rates for the transit time | 0.3870262 |
| sub_pixel_coord | float | * | var [10] | pix | Subpixel coordinate AL | [0.979893 0.405415 0.275509 0.558411 0.584133 0.847534 0.795776 0.750645  0.7520 |
| mu | float | * | var [10] | pix | Ac coordinate of the image (or window centre) on a CCD | [716. 718. 720. 722. 724. 725. 727. 729. 731. 733.] |

## 6776475124752241920_EPOCH_FLAGS_NSS.zip

Files in zip: ['EPOCH_FLAGS_NSS_Gaia_DR4_6776475124752241920.xml']

### EPOCH_FLAGS_NSS_Gaia_DR4_6776475124752241920.xml: 168 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| source_id_secondary | long |  | () |  | Source Identifier for the secondary source | 0 |
| solution_type | char | * | var [1] |  | NSS model adopted | SB1 |
| transit_id | long |  | () |  | Transit Identifier | 17935178791669834 |
| al_ccd_used | boolean | * | var [0, 10] |  | CCD AL measurement used in transit average | [] |
| al_used | boolean |  | () |  | AL transit astrometry used | False |
| g_used | boolean |  | () |  | G transit photometry used | False |
| bp_used | boolean |  | () |  | BP transit photometry used | False |
| rp_used | boolean |  | () |  | RP transit photometry used | False |
| rv_used | boolean |  | () |  | Transit radial velocity used | True |

## 743785432546169088_EPOCH_ASTROMETRY.zip

Files in zip: ['EPOCH_ASTROMETRY_Gaia_DR4_743785432546169088.xml']

### EPOCH_ASTROMETRY_Gaia_DR4_743785432546169088.xml: 79 rows

| name | datatype | arraysize | shape | unit | description | first_value |
|---|---|---|---|---|---|---|
| transit_id | long |  | () |  | Transit Identifier | 58930058433556891 |
| agis_source_excess_noise | float |  | () | mas | the unscaled AGIS Source Excess Noise | 0.06282425 |
| obs_time_tcb | long | * | var [10] | ns | effective observing time as TCB | [212765492493850701 212765502408330704 212765507263987700  212765512123900329 21 |
| obs_time_bary_corr | float |  | () | ns | barycentric correction to obsTimeTcb | -3.4943058e+11 |
| scan_pos_angle | double | * | var [10] | deg | Position angle of the scan | [-151.685019 -151.685475 -151.685698 -151.685921 -151.686145 -151.686368  -151.6 |
| zeta | float |  | () | deg | across-scan field angle zeta of the reference point (ra0, dec0) | -0.3873134 |
| parallax_factor_al | float |  | () |  | Parallax factor AL | 0.117412135 |
| parallax_factor_ac | float |  | () |  | Parallax factor AC | 0.7254137 |
| colour_factor_al | float | * | var [10] |  | colour factor AL | [11.963175  5.812994  4.200556  3.080545  2.805923  2.010826  0.510996  -0.33115 |
| colour_factor_ac | float | * | var [10] |  | colour factor AC | [-0.403903  0.899439  0.576359  1.210636 -0.695756  0.358186  1.279981  -0.18961 |
| nu_eff_used_in_astrometry | float |  | () | 1 / um | colour (i.e. effective wavenumber) used in AGIS (and in IPD) | 1.5961354 |
| nu_eff_error | float |  | () | 1 / um | standard error of nuEffUsedInAstrometry | 0.00013922101 |
| centroid_pos_al | double | * | var [10] | mas | Local plane coordinate (w) of image centroid AL | [-7.309963 -7.477115 -7.73593  -7.673347 -7.529914 -7.381229 -7.450439  -7.86932 |
| centroid_pos_ac | double | * | var [0] | mas | Local plane coordinate (z) of image centroid AC | [] |
| calculated_pos_ac | double | * | var [10] | mas | Calculated Local plane coordinate (z) | [20.786466 20.635848 20.741195 20.738727 20.737749 20.73781  20.731559  20.73240 |
| centroid_pos_error_al | float | * | var [10] | mas | standard error of centroidPosAl | [0.096957 0.081472 0.059315 0.062183 0.062917 0.053371 0.063921 0.069821  0.0498 |
| centroid_pos_error_ac | float | * | var [0] | mas | standard error of centroidPosAc | [] |
| used_by_agis_al | boolean | * | var [10] |  | whether the CCD transit was used in AL by AGIS-DR4 | [False  True  True  True  True  True  True  True  True  True] |
| used_by_agis_ac | boolean | * | var [10] |  | whether the CCD transit was used in AC by AGIS-DR4 | [False False False False False False False False False False] |
| transit_acq_flags | short |  | () |  | Transit-level information on the on-board acquisition | 8256 |
| transit_proc_flags | short |  | () |  | Transit-level information on the processing results | 8756 |
| ccd_proc_flags | short | * | var [10] |  | CCD-level information on the processing results | [ 832 9024  832  832  832  832  832  832  832  832] |
| multipeak | boolean |  | () |  | True if the AstroElementary is multipeak; false otherwise | False |
| blended | boolean |  | () |  | True if the peak for this source is also matched to another source | False |
| ipd_error_al | float | * | var [10] | mas | standard error of IDU IPD centroid AL | [0.096952 0.05794  0.046769 0.039912 0.036277 0.035761 0.037858 0.039555  0.0357 |
| ipd_error_ac | float | * | var [10] | mas | standard error of IDU IPD centroid AC (NaN for 1d windows) | [0.307427 0.197979 0.15907  0.153504 0.168455 0.164692 0.145249 0.145134  0.1633 |
| g_mag | float |  | () | mag | G Magnitude, either from CU5 or from on-board estimate | 11.382533 |
| g_class | short |  | () |  | Window class used in SM, AF and XP | 1 |
| gates | short | * | var [10] |  | Gate information for all CCDs | [12  0  0  0  0  0  0  0  0  0] |
| source_dist_to_last_ci | float | * | var [10] | pix | source distance to last charge injection | [        nan  366.157288 1624.793213  879.759155  134.539963 1389.309082   644.0 |
| ac_rate | float |  | () | pix / s | AstroElementary AC rates for the transit time | -0.07570769 |
| sub_pixel_coord | float | * | var [10] | pix | Subpixel coordinate AL | [0.529144 0.522491 0.158356 0.124329 0.905167 0.674316 0.396317 0.261841  0.9719 |
| mu | float | * | var [10] | pix | Ac coordinate of the image (or window centre) on a CCD | [412. 412. 411. 411. 411. 411. 410. 410. 410. 410.] |

## 743785432546169088_EPOCH_FLAGS_NSS.zip

Files in zip: []
