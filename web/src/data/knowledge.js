/**
 * Trilingual (EN/HI/BN) Knowledge Base: Simple Mode (Classes 6–12) vs Engineering Mode (B.Tech)
 * Plus Offline AI Tutor FAQ & Trilingual Quiz Bank!
 * STRICT HONESTY: Confirmed ISRO/LPSC/URSC/NASA facts clearly separated from estimated CAD values.
 */
export function getPartKnowledge(part, lang = "en") {
  const id = part.id;
  const g = part.group;

  // Specific rich entries for major systems (Simple vs Engineering)
  const rules = [
    {
      match: /VIK_08|VIK_09|VIK_10|VIK_11/,
      simple: {
        en: "One of Vikram's 4 main rocket engines. Just like stepping gently on a car brake, Vikram adjusts their flame power to slow down smoothly and land softly on the Moon.",
        hi: "यह विक्रम के 4 मुख्य रॉकेट इंजनों में से एक है। कार के ब्रेक की तरह, विक्रम इनकी ताकत घटा-बढ़ाकर चाँद पर धीरे से उतरता है।",
        bn: "বিক্রমের ৪টি মূল রকেট ইঞ্জিনের একটি। গাড়ির ব্রেকের মতোই এদের শক্তি কমিয়ে-বাড়িয়ে বিক্রম চাঁদে নরমভাবে নামে।"
      },
      eng: {
        en: "ISRO LPSC 800 N regeneratively/radiatively cooled bipropellant thruster (MMH/MON-3). Throttles continuously across 360–800 N (CONFIRMED) with TFCV valves. Mounted on R=580 mm diamond (est.).",
        hi: "ISRO LPSC 800 N बाइप्रोपेलेंट इंजन (MMH/MON-3)। TFCV वाल्व से 360–800 N तक थ्रॉटल (पुष्ट)। R=580 mm डायमंड व्यवस्था (अनुमानित)।",
        bn: "ISRO LPSC 800 N বাইপ্রোপেল্যান্ট ইঞ্জিন (MMH/MON-3)। TFCV ভালভের মাধ্যমে 360–800 N থ্রটল করে (নিশ্চিত)। R=580 mm ডায়মন্ড লেআউট (আনুমানিক)।"
      }
    },
    {
      match: /PM_09_Engine_440N_LAM/,
      simple: {
        en: "The Propulsion Module's main rocket engine that pushed Chandrayaan-3 all the way from Earth orbit into orbit around the Moon.",
        hi: "प्रोपल्शन मॉड्यूल का मुख्य इंजन, जिसने चंद्रयान-3 को पृथ्वी की कक्षा से चाँद की कक्षा तक पहुँचाया।",
        bn: "প্রপালশন মডিউলের মূল ইঞ্জিন, যা চন্দ্রযান-৩ কে পৃথিবীর কক্ষপথ থেকে চাঁদের কক্ষপথে নিয়ে যায়।"
      },
      eng: {
        en: "440 N Liquid Apogee Motor (LAM, CONFIRMED) burning MMH + MON-3 with high-emissivity C/SiC or coated niobium radiative bell and white ceramic thermal collar.",
        hi: "440 N लिक्विड अपोजी मोटर (LAM, पुष्ट), MMH + MON-3 ईंधन, उच्च-विकिरणशील नोज़ल बेल और सफेद सिरेमिक हीटशील्ड।",
        bn: "440 N লিকুইড অ্যাপোজি মোটর (LAM, নিশ্চিত), MMH + MON-3 জ্বালানি, রেডিয়েটিভ নজল বেল ও সাদা সিরামিক হিটশিল্ড।"
      }
    },
    {
      match: /PM_05|PM_06/,
      simple: {
        en: "One of the two huge titanium fuel tanks inside the Propulsion Module. Together they carry almost 1,700 kg of rocket fuel!",
        hi: "प्रोपल्शन मॉड्यूल के अंदर लगे दो बड़े टाइटेनियम ईंधन टैंकों में से एक। दोनों मिलाकर ~1,696 किग्रा ईंधन रखते हैं!",
        bn: "প্রপালশন মডিউলের ভেতরের দুটি বড় টাইটানিয়াম জ্বালানি ট্যাংকের একটি। একসাথে প্রায় ১,৬৯৬ কেজি জ্বালানি ধরে!"
      },
      eng: {
        en: "780 L Ti-6Al-4V propellant tank (2×780 L CONFIRMED; modeled CAD internal volume ~784.7 L). Holds hypergolic MMH or MON-3. Exact internal dome/PMD shape is proprietary (ESTIMATED).",
        hi: "780 L Ti-6Al-4V टैंक (2×780 L पुष्ट; CAD आयतन ~784.7 L)। हाइपरगोलिक MMH/MON-3 भरता है। आंतरिक आकार अनुमानित।",
        bn: "780 L Ti-6Al-4V ট্যাংক (2×780 L নিশ্চিত; CAD আয়তন ~784.7 L)। MMH বা MON-3 রাখে। ভেতরের নকশা আনুমানিক।"
      }
    },
    {
      match: /VIK_05|VIK_06/,
      simple: {
        en: "One of Vikram's two titanium fuel tanks holding the liquid fuel needed for braking and landing softly on the Moon.",
        hi: "विक्रम के दो टाइटेनियम ईंधन टैंकों में से एक, जिसमें चाँद पर उतरने का तरल ईंधन रहता है।",
        bn: "বিক্রমের দুটি টাইটানিয়াম জ্বালানি ট্যাংকের একটি, যা অবতরণের জন্য তরল জ্বালানি ধরে রাখে।"
      },
      eng: {
        en: "470 L Ti-6Al-4V tank (2×470 L CONFIRMED; 1.04 t MMH+MON-3 propellant). Modeled CAD solid volumes ~470 L & ~474 L; internal mounting geometry ESTIMATED.",
        hi: "470 L Ti-6Al-4V टैंक (2×470 L पुष्ट; ~1.04 टन ईंधन)। आंतरिक माउंटिंग आकार अनुमानित।",
        bn: "470 L Ti-6Al-4V ট্যাংক (2×470 L নিশ্চিত; ~1.04 টন জ্বালানি)। ভেতরের মাউন্টিং আনুমানিক।"
      }
    },
    {
      match: /LEG_|FP_/,
      simple: {
        en: "Part of Vikram's shock-absorbing landing leg. Just like a bicycle suspension + cushioned shoes, it absorbs the bump when Vikram touches the Moon so nothing breaks!",
        hi: "विक्रम के झटका-सहन करने वाले पैर का हिस्सा। साइकिल के शॉकर और गद्देदार जूते की तरह यह लैंडिंग के झटके को सोखता है!",
        bn: "বিক্রমের শক-শোষণকারী পায়ের অংশ। সাইকেলের সাসপেনশন ও কুশনযুক্ত জুতোর মতো অবতরণের ধাক্কা সামলায়!"
      },
      eng: {
        en: "Multi-element landing gear assembly: MLI-wrapped upper primary strut, dark gunmetal-olive hydraulic damper barrel, chrome telescoping piston rod, A-frame V-braces, clevis lock nuts & closed crushable honeycomb footpad (overall dims ESTIMATED from ISRO photos).",
        hi: "लैंडिंग गियर: MLI ऊपरी स्ट्रट, हाइड्रोलिक डैम्पर बैरल, क्रोम पिस्टन, V-ब्रेस, क्लीविस नट और बंद क्रशेबल हनीकॉम्ब फुटपैड (सटीक माप अनुमानित)।",
        bn: "ল্যান্ডিং গিয়ার: MLI আপার স্ট্রাট, হাইড্রোলিক ড্যাম্পার ব্যারেল, ক্রোম পিস্টন, V-ব্রেস, ক্লিভিস নাট ও বদ্ধ ক্র্যাশেবল হানিকম্ব ফুটপ্যাড (মাপ আনুমানিক)।"
      }
    },
    {
      match: /Harness|Umbilical/,
      simple: {
        en: "Color-coded electrical cables connecting the battery, computers, sensors, and engines — just like nerves carrying signals inside our body!",
        hi: "रंगीन बिजली और सिग्नल के तार जो बैटरी, कंप्यूटर, सेंसर और इंजन को जोड़ते हैं — हमारे शरीर की नसों की तरह!",
        bn: "রঙিন বৈদ্যুতিক ও সিগন্যাল তার যা ব্যাটারি, কম্পিউটার, সেন্সর ও ইঞ্জিনকে যুক্ত করে — আমাদের স্নায়ুর মতো!"
      },
      eng: {
        en: "Orthogonally routed 90° cable-tray harness bundles (shown in Engineering Mode): Red=28–42 V Power bus, Blue=MIL-STD-1553 / telemetry data, Orange=Pyro separation commands, Yellow=Sensor/payload lines. Routing path ESTIMATED.",
        hi: "90° केबल-ट्रे वायरिंग (इंजीनियरिंग मोड में): लाल=पावर बस, नीला=डेटा/टेलीमेट्री, नारंगी=पायरो सेपरेशन, पीला=सेंसर। मार्ग अनुमानित।",
        bn: "90° কেব্‌ল-ট্রে ওয়্যারিং (ইঞ্জিনিয়ারিং মোডে): লাল=পাওয়ার বাস, নীল=ডেটা, কমলা=পাইরো, হলুদ=সেন্সর। পথ আনুমানিক।"
      }
    },
    {
      match: /PAY_02_ChaSTE/,
      simple: {
        en: "A space thermometer probe that pokes 10 cm into the Moon's dusty soil to measure how cold or warm it is just beneath the surface.",
        hi: "एक थर्मामीटर प्रोब जो चाँद की मिट्टी में ~10 सेमी अंदर जाकर तापमान मापता है।",
        bn: "একটি থার্মোমিটার প্রোব যা চাঁদের মাটির ~১০ সেমি গভীরে ঢুকে তাপমাত্রা মাপে।"
      },
      eng: {
        en: "Chandra's Surface Thermophysical Experiment (SPL/PRL, CONFIRMED): 10 RTD temperature sensors + heater element penetrating ~100 mm into lunar regolith to measure thermal conductivity.",
        hi: "ChaSTE (SPL/PRL, पुष्ट): 10 RTD तापमान सेंसर और हीटर जो ~100 mm गहराई तक जाकर तापीय चालकता मापते हैं।",
        bn: "ChaSTE (SPL/PRL, নিশ্চিত): ১০টি RTD তাপমাত্রা সেন্সর ও হিটার যা ~১০০ মিমি গভীরে তাপ পরিবাহিতা মাপে।"
      }
    },
    {
      match: /PAY_03_ILSA/,
      simple: {
        en: "A super-sensitive Moonquake detector placed on the ground to feel tiny shakes or vibrations from meteorites and inside the Moon.",
        hi: "एक अति-संवेदनशील चंद्र-कंपन (Moonquake) डिटेक्टर जो जमीन पर रखे जाने के बाद छोटे कंपन महसूस करता है।",
        bn: "একটি অতি-সংবেদনশীল চন্দ্রকম্প (Moonquake) ডিটেক্টর যা মাটিতে নেমে সূক্ষ্ম কম্পন শনাক্ত করে।"
      },
      eng: {
        en: "Instrument for Lunar Seismic Activity (LEOS, CONFIRMED): 3-axis MEMS capacitive accelerometer array deployed from the lander deck to the regolith via tethered latch mechanism.",
        hi: "ILSA (LEOS, पुष्ट): 3-अक्ष MEMS एक्सेलेरोमीटर जो सतह पर उतरकर भूकंपीय कंपन रिकॉर्ड करता है।",
        bn: "ILSA (LEOS, নিশ্চিত): ৩-অক্ষের MEMS অ্যাক্সেলেরোমিটার যা ভূমিকম্পীয় কম্পন মাপে।"
      }
    },
    {
      match: /PAY_01_RAMBHA_LP/,
      simple: {
        en: "A thin boom stick with a metal ball at the tip that measures the charged particles (plasma) floating just above the Moon's surface.",
        hi: "एक लंबी छड़ जिसके सिरे पर धातु की गेंद है — यह चाँद की सतह के ऊपर तैरते आवेशित कणों (प्लाज़्मा) को मापती है।",
        bn: "মাথায় ধাতব বলসহ একটি সরু দণ্ড যা চাঁদের পৃষ্ঠের ওপর ভাসমান চার্জিত কণা (প্লাজমা) মাপে।"
      },
      eng: {
        en: "RAMBHA-LP (SPL, CONFIRMED): ~50 mm gold-coated spherical Langmuir probe on ~1 m deployable CFRP boom measuring near-surface electron/ion plasma density & energy.",
        hi: "RAMBHA-LP (SPL, पुष्ट): ~1 मीटर CFRP बूम पर Ø50 mm लैंगम्यूयर प्रोब, जो सतही प्लाज़्मा घनत्व मापता है।",
        bn: "RAMBHA-LP (SPL, নিশ্চিত): ~১ মিটার CFRP বুমে Ø50 মিমি ল্যাংমুইর প্রোব, যা প্লাজমা ঘনত্ব মাপে।"
      }
    },
    {
      match: /PM_15|PM_16|PM_17/,
      simple: {
        en: "SHAPE watches Earth from lunar orbit like a faraway planet so scientists can learn what signs of life look like on alien worlds!",
        hi: "SHAPE चाँद की कक्षा से पृथ्वी को दूर के ग्रह की तरह देखता है ताकि वैज्ञानिक बाहरी ग्रहों पर जीवन के संकेत पहचान सकें!",
        bn: "SHAPE চাঁদের কক্ষপথ থেকে পৃথিবীকে দূরবর্তী গ্রহের মতো পর্যবেক্ষণ করে যেন ভিনগ্রহে প্রাণের লক্ষণ চেনা যায়!"
      },
      eng: {
        en: "Spectro-polarimetry of HAbitable Planet Earth (URSC, CONFIRMED): 4.8 kg, ~25 W, 1.0–1.7 µm NIR band, 2–4 nm spectral resolution, 2.6° FOV, green/black anodized EODS housing.",
        hi: "SHAPE (URSC, पुष्ट): 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2–4 nm रिज़ॉल्यूशन, 2.6° FOV।",
        bn: "SHAPE (URSC, নিশ্চিত): 4.8 kg, ~25 W, 1.0–1.7 µm NIR, 2–4 nm রেজোলিউশন, 2.6° FOV।"
      }
    },
    {
      match: /PRAG_/,
      simple: {
        en: "Pragyan is the 6-wheel lunar rover that rode down Vikram's ramp! It uses sunlight for electricity and carries laser & X-ray labs to study Moon rocks.",
        hi: "प्रज्ञान 6 पहियों वाला रोवर है जो रैंप से चाँद की मिट्टी पर उतरा! यह धूप से बिजली बनाता है और लेज़र व एक्स-रे से चट्टानों की जाँच करता है।",
        bn: "প্রজ্ঞান হলো ৬ চাকার রোভার যা র‍্যাম্প বেয়ে চাঁদে নামে! এটি রোদ থেকে বিদ্যুৎ নেয় এবং লেজার ও এক্স-রে দিয়ে পাথর পরীক্ষা করে।"
      },
      eng: {
        en: "Pragyan Rover (CONFIRMED): 917×750×397 mm, 26 kg, 50 W hinged GaAs solar panel, passive 6-wheel rocker-bogie (~180 mm wheels est.), APXS + LIBS spectrometers + 2×1 MP stereo NavCams.",
        hi: "प्रज्ञान रोवर (पुष्ट): 917×750×397 mm, 26 kg, 50 W सोलर पैनल, 6-व्हील रॉकर-बोगी, APXS, LIBS और स्टीरियो NavCams।",
        bn: "প্রজ্ঞান রোভার (নিশ্চিত): 917×750×397 mm, 26 kg, 50 W সোলার প্যানেল, ৬-চাকার রকার-বগি, APXS, LIBS ও NavCams।"
      }
    },
    {
      match: /RAMP_/,
      simple: {
        en: "The folding metal bridge on Vikram's front face! After landing, it unfolds down to the ground so Pragyan can drive safely onto the Moon.",
        hi: "विक्रम के सामने लगा फोल्डिंग पुल! लैंडिंग के बाद यह जमीन तक खुलता है ताकि प्रज्ञान सुरक्षित बाहर निकल सके।",
        bn: "বিক্রমের সামনের ভাঁজ-করা সেতু! অবতরণের পর এটি মাটিতে নামে যেন প্রজ্ঞান নিরাপদে বেরোতে পারে।"
      },
      eng: {
        en: "2-stage hinged rover deployment ramp (visual layout from ISRO photos/drawings). Outer door shows Tricolor INDIA/ISRO plaque + upper/lower optical calibration checkerboards. Exact hinge coordinates ESTIMATED.",
        hi: "2-चरणीय रैंप; बाहरी दरवाज़े पर तिरंगा ISRO/INDIA पट्टिका और कैलिब्रेशन चेकरबोर्ड है। सटीक हिंज माप अनुमानित।",
        bn: "২-ধাপের র‍্যাম্প; বাইরের দরজায় তেরঙা ISRO/INDIA ফলক ও চেকারবোর্ড আছে। সঠিক হিঞ্জ মাপ আনুমানিক।"
      }
    },
    {
      match: /MLI/,
      simple: {
        en: "Shiny crinkled gold foil blanket (MLI) that acts like a super thermos — keeping the inside warm during freezing Moon nights and cool in harsh sunlight!",
        hi: "चमकदार सुनहरी पन्नी (MLI) जो थर्मस की तरह अंतरिक्ष यान को भीषण ठंड और गर्मी से बचाती है!",
        bn: "চকচকে সোনালী ফয়েল (MLI) যা থার্মোসের মতো মহাকাশযানকে তীব্র ঠান্ডা ও গরম থেকে রক্ষা করে!"
      },
      eng: {
        en: "Multi-Layer Insulation (Kapton/aluminized Mylar blankets, CONFIRMED visually). Reflects solar radiative flux and minimizes conductive/radiative heat leak across lunar thermal extremes.",
        hi: "मल्टी-लेयर इंसुलेशन (Kapton/Mylar)। सूर्य की गर्मी को परावर्तित कर थर्मल संतुलन बनाए रखता है।",
        bn: "মাল্টি-লেয়ার ইনসুলেশন (Kapton/Mylar)। সৌর বিকিরণ প্রতিফলিত করে তাপমাত্রা নিয়ন্ত্রণ করে।"
      }
    },
    {
      match: /VIK_SP_|PM_29_Solar_Wing/,
      simple: {
        en: "Solar panels that turn bright sunlight into electricity to power Vikram's computers, radios, heaters, and battery charger.",
        hi: "सोलर पैनल जो धूप को बिजली में बदलकर कंप्यूटर, रेडियो और बैटरी को ऊर्जा देते हैं।",
        bn: "সোলার প্যানেল যা সূর্যের আলোকে বিদ্যুতে রূপান্তরিত করে কম্পিউটার, রেডিও ও ব্যাটারি চালায়।"
      },
      eng: {
        en: id.includes("PM_29")
          ? "PM single-sided vertical solar wing: 758 W peak power (CONFIRMED); ~1,650×1,380 mm panel size ESTIMATED from ISRO photos."
          : "Vikram triple-junction GaAs solar array: 738 W total across +X, −X, and stepped/notched +Y faces (CONFIRMED; −Y is reserved for rover ramp).",
        hi: id.includes("PM_29")
          ? "PM सोलर विंग: 758 W पीक पावर (पुष्ट); पैनल आकार अनुमानित।"
          : "विक्रम GaAs सोलर एरे: +X, −X और +Y पर कुल 738 W (पुष्ट; −Y पर रैंप दरवाज़ा है)।",
        bn: id.includes("PM_29")
          ? "PM সোলার উইং: 758 W পিক পাওয়ার (নিশ্চিত); মাপ আনুমানিক।"
          : "বিক্রম GaAs সোলার অ্যারে: +X, −X এবং +Y-তে মোট 738 W (নিশ্চিত)।"
      }
    },
    {
      match: /PAY_04_NASA_LRA/,
      simple: {
        en: "A tiny mirror button gifted by NASA, mounted on Vikram's top deck corner, that bounces laser beams back from orbiting satellites so scientists always know exactly where Vikram is resting!",
        hi: "विक्रम के ऊपरी डेक के कोने पर लगा NASA द्वारा दिया गया छोटा शीशा-बटन, जो ऑर्बिटर की लेज़र किरण वापस लौटाकर विक्रम की सटीक स्थिति बताता है!",
        bn: "বিক্রমের উপরের ডেকের কোণে বসানো NASA-র দেওয়া ছোট্ট আয়না-বোতাম, যা অরবিটারের লেজার রশ্মি ফিরিয়ে বিক্রমের সঠিক অবস্থান জানায়!"
      },
      eng: {
        en: "NASA Laser Retroreflector Array (CONFIRMED): Ø51.1 × 16.5 mm (~20 g, Ø60 mm flange) gold-anodized dome on Vikram's top deck corner housing 8 × Ø12.7 mm quartz corner-cube prisms for passive lunar laser ranging.",
        hi: "NASA LRA (पुष्ट): विक्रम के ऊपरी डेक कोने पर Ø51.1 × 16.5 mm (~20 g), 8 × Ø12.7 mm क्वार्ट्ज कॉर्नर-क्यूब प्रिज्म के साथ पैसिव लेज़र रेंजिंग के लिए।",
        bn: "NASA LRA (নিশ্চিত): বিক্রমের উপরের ডেকের কোণে Ø51.1 × 16.5 mm (~20 g), ৮ × Ø12.7 mm কোয়ার্টজ কর্নার-কিউব প্রিজমসহ প্যাসিভ লেজার রেঞ্জিংয়ের জন্য।"
      }
    }
  ];

  const found = rules.find((r) => r.match.test(id));
  if (found) {
    return {
      simple: found.simple[lang] || found.simple.en,
      eng: found.eng[lang] || found.eng.en,
    };
  }

  const fbSimple = {
    en: part.description || `Subsystem part belonging to ${g}.`,
    hi: part.description ? `${part.description} (उप-प्रणाली: ${g})` : `${g} उप-प्रणाली का हिस्सा।`,
    bn: part.description ? `${part.description} (সাবসিস্টেম: ${g})` : `${g} সাবসিস্টেমের অংশ।`,
  };
  const fbEng = {
    en: `${part.description || "CAD sub-assembly component."} [${part.accuracy} — see FreeCAD B-Rep specs & bounding box below.]`,
    hi: `${part.description || "CAD उप-घटक।"} [${part.accuracy} — नीचे FreeCAD B-Rep विवरण और बाउंडिंग बॉक्स देखें।]`,
    bn: `${part.description || "CAD সাব-অ্যাসেম্বলি অংশ।"} [${part.accuracy} — নিচে FreeCAD B-Rep বিবরণ ও বাউন্ডিং বক্স দেখুন।]`,
  };
  return {
    simple: fbSimple[lang] || fbSimple.en,
    eng: fbEng[lang] || fbEng.en,
  };
}

export function offlineTutorReply(question, lang = "en", selectedPart = null) {
  const q = question.toLowerCase();
  const partCtx = selectedPart ? ` (Selected part: ${selectedPart.label} [${selectedPart.accuracy}])` : "";
  if (q.includes("lra") || q.includes("retroreflector") || q.includes("nasa") || q.includes("mirror") || q.includes("लेज़र") || q.includes("লেজার")) {
    return {
      en: `NASA's Laser Retroreflector Array (LRA, CONFIRMED) sits on Vikram's top deck corner: Ø51.1 × 16.5 mm (~20 g, Ø60 mm flange) containing 8 × Ø12.7 mm quartz corner-cube prisms that passively bounce orbiter laser beams back to pinpoint Vikram's location.`,
      hi: `NASA का LRA (पुष्ट) विक्रम के ऊपरी डेक कोने पर लगा है: Ø51.1 × 16.5 mm (~20 g) जिसमें 8 क्वार्ट्ज प्रिज्म ऑर्बिटर की लेज़र किरण वापस लौटाकर सटीक स्थान बताते हैं।`,
      bn: `NASA-র LRA (নিশ্চিত) বিক্রমের উপরের ডেকের কোণে আছে: Ø51.1 × 16.5 mm (~20 g), এতে ৮টি কোয়ার্টজ প্রিজম আছে যা অরবিটারের লেজার ফিরিয়ে সঠিক অবস্থান জানায়।`
    }[lang] || "";
  }
  if (q.includes("leg") || q.includes("footpad") || q.includes("honeycomb") || q.includes("damper") || q.includes("suspension") || q.includes("पैर") || q.includes("हनीकॉम्ब") || q.includes("পা") || q.includes("হানিকম্ব")) {
    return {
      en: `Vikram uses 4 shock-absorbing landing legs with dark gunmetal-olive hydraulic damper barrels, chrome telescoping pistons, A-frame V-braces, and closed burnished amber-bronze crushable honeycomb footpads (visual config CONFIRMED; exact internal dimensions ESTIMATED from ISRO photos).`,
      hi: `विक्रम में 4 झटका-सहन करने वाले पैर हैं जिनमें हाइड्रोलिक डैम्पर, क्रोम पिस्टन, V-ब्रेस और बंद क्रशेबल हनीकॉम्ब फुटपैड लगे हैं (संरचना पुष्ट; सटीक माप अनुमानित)।`,
      bn: `বিক্রমে ৪টি শক-শোষণকারী পা আছে, যাতে হাইড্রোলিক ড্যাম্পার, ক্রোম পিস্টন, V-ব্রেস ও বদ্ধ ক্র্যাশেবল হানিকম্ব ফুটপ্যাড আছে (কাঠামো নিশ্চিত; সঠিক মাপ আনুমানিক)।`
    }[lang] || "";
  }
  if (q.includes("engine") || q.includes("800") || q.includes("thrust") || q.includes("इंजन") || q.includes("ইঞ্জিন")) {
    return {
      en: `Vikram uses 4 × 800 N LPSC throttleable bipropellant engines (MMH + MON-3), throttling continuously down to 360 N (CONFIRMED). It also has 8 × 58 N attitude thrusters. The Propulsion Module carries 1 × 440 N LAM + 8 × 22 N thrusters.${partCtx}`,
      hi: `विक्रम में 4 × 800 N LPSC थ्रॉटेबल इंजन हैं (360–800 N, पुष्ट) और 8 × 58 N थ्रस्टर हैं। प्रोपल्शन मॉड्यूल में 1 × 440 N LAM और 8 × 22 N थ्रस्टर हैं।${partCtx}`,
      bn: `বিক্রমে ৪ × ৮০০ N LPSC থ্রটলযোগ্য ইঞ্জিন (৩৬০–৮০০ N, নিশ্চিত) এবং ৮ × ৫৮ N থ্রাস্টার আছে। প্রপালশন মডিউলে ১ × ৪৪০ N LAM ও ৮ × ২২ N থ্রাস্টার আছে।${partCtx}`
    }[lang] || "";
  }
  if (q.includes("chaste") || q.includes("temp") || q.includes("soil") || q.includes("तापमान") || q.includes("তাপমাত্রা") || q.includes("মাটি")) {
    return {
      en: `ChaSTE (Chandra's Surface Thermophysical Experiment, CONFIRMED) pushes a probe ~10 cm into the Moon's regolith with 10 RTD temperature sensors and a heater to measure thermal conductivity.`,
      hi: `ChaSTE (पुष्ट) चाँद की मिट्टी में ~10 सेमी गहराई तक 10 RTD सेंसर से तापमान और तापीय चालकता मापता है।`,
      bn: `ChaSTE (নিশ্চিত) চাঁদের মাটির ~১০ সেমি গভীরে ১০টি RTD সেন্সর দিয়ে তাপমাত্রা ও তাপ পরিবাহিতা মাপে।`
    }[lang] || "";
  }
  if (q.includes("pragyan") || q.includes("rover") || q.includes("wheel") || q.includes("रोवर") || q.includes("রোভার")) {
    return {
      en: `Pragyan (CONFIRMED) is a 26 kg, 917 × 750 × 397 mm 6-wheel passive rocker-bogie rover powered by a 50 W hinged solar panel. It carries APXS, LIBS, and 2× 1 MP stereo NavCams.`,
      hi: `प्रज्ञान (पुष्ट) 26 किग्रा, 917×750×397 mm का 6-पहिया रॉकर-बोगी रोवर है जिसमें 50 W सोलर पैनल, APXS और LIBS लगे हैं।`,
      bn: `প্রজ্ঞান (নিশ্চিত) ২৬ কেজি, ৯১৭×৭৫০×৩৯৭ মিমি ৬-চাকার রকার-বগি রোভার। এতে ৫০ W সোলার প্যানেল, APXS ও LIBS আছে।`
    }[lang] || "";
  }
  if (q.includes("tank") || q.includes("fuel") || q.includes("mass") || q.includes("ईंधन") || q.includes("জ্বালানি")) {
    return {
      en: `CONFIRMED ISRO masses & tanks: Propulsion Module wet 2,148 kg (1,696.39 kg fuel in 2 × 780 L Ti tanks). Vikram + Pragyan wet 1,749.86 kg (2 × 470 L Ti tanks, ~1.04 t propellant). Internal dome/baffle CAD shapes are ESTIMATED.`,
      hi: `पुष्ट द्रव्यमान व टैंक: प्रोपल्शन मॉड्यूल 2,148 kg (2 × 780 L टैंक)। विक्रम + प्रज्ञान 1,749.86 kg (2 × 470 L टैंक)। आंतरिक आकार अनुमानित।`,
      bn: `নিশ্চিত তথ্য: প্রপালশন মডিউল ২,১৪৮ কেজি (২ × ৭৮০ L ট্যাংক)। বিক্রম + প্রজ্ঞান ১,৭৪৯.৮৬ কেজি (২ × ৪৭০ L ট্যাংক)। ভেতরের নকশা আনুমানিক।`
    }[lang] || "";
  }
  if (q.includes("gold") || q.includes("mli") || q.includes("foil") || q.includes("गोल्ड") || q.includes("सुनहरी") || q.includes("पन्नी") || q.includes("সোনালী") || q.includes("গোল্ড") || q.includes("ফয়েল")) {
    return {
      en: `The shiny crinkled gold blanket is Multi-Layer Insulation (Kapton/aluminized Mylar). In vacuum there's no air to block heat, so MLI reflects sunlight and traps internal warmth during brutal Moon nights (+120°C to −180°C)!`,
      hi: `सुनहरी पन्नी MLI (Kapton/Mylar) है। यह भीषण सौर गर्मी को परावर्तित करती है और ठंडी चंद्र रातों में अंदर की गर्मी बचाती है।`,
      bn: `সোনালী ফয়েল হলো MLI (Kapton/Mylar)। এটি সূর্যের তীব্র তাপ প্রতিফলিত করে এবং শীতল রাতে ভেতরের উষ্ণতা ধরে রাখে।`
    }[lang] || "";
  }
  return {
    en: `Offline Tutor (set a Cloudflare/Vercel proxy URL below for live Gemini answers!)${partCtx}:\n• Ask about: "engines", "tanks", "Pragyan", "ChaSTE", "NASA LRA", "landing legs", or "gold foil".\n• Every part badge shows CONFIRMED (ISRO/LPSC/NASA) vs ESTIMATED (photogrammetry CAD).`,
    hi: `ऑफलाइन ट्यूटर (लाइव AI के लिए नीचे प्रॉक्सी URL डालें)${partCtx}:\n• पूछें: "engines", "tanks", "Pragyan", "ChaSTE", "NASA LRA", "landing legs", या "gold foil"।`,
    bn: `অফলাইন টিউটর (লাইভ AI-এর জন্য নিচে প্রক্সি URL দিন)${partCtx}:\n• জিজ্ঞেস করুন: "engines", "tanks", "Pragyan", "ChaSTE", "NASA LRA", "landing legs", বা "gold foil"।`
  }[lang] || "";
}

export const QUIZ_BANK = [
  {
    level: "general",
    q: {
      en: "What is the thrust range of each of Vikram's 4 main landing engines?",
      hi: "विक्रम के 4 मुख्य लैंडिंग इंजनों में से प्रत्येक की थ्रस्ट सीमा क्या है?",
      bn: "বিক্রমের ৪টি মূল ইঞ্জিনের প্রতিটির থ্রাস্ট সীমা কত?"
    },
    opts: {
      en: ["100–250 N", "360–800 N (CONFIRMED)", "1,200–2,000 N", "440 N fixed"],
      hi: ["100–250 N", "360–800 N (पुष्ट)", "1,200–2,000 N", "440 N स्थिर"],
      bn: ["100–250 N", "360–800 N (নিশ্চিত)", "1,200–2,000 N", "440 N স্থির"]
    },
    ans: 1,
    exp: {
      en: "Confirmed by LPSC/ISRO: Vikram uses 4 × 800 N throttleable engines capable of throttling smoothly down to 360 N.",
      hi: "LPSC/ISRO द्वारा पुष्ट: विक्रम में 4 × 800 N इंजन हैं जो 360 N तक थ्रॉटल हो सकते हैं।",
      bn: "LPSC/ISRO নিশ্চিত: বিক্রমে ৪ × ৮০০ N ইঞ্জিন আছে যা ৩৬০ N পর্যন্ত থ্রটল করে।"
    }
  },
  {
    level: "general",
    q: {
      en: "Which scientific payload drills ~10 cm into the lunar soil to measure temperature?",
      hi: "कौन सा पेलोड तापमान मापने के लिए चाँद की मिट्टी में ~10 सेमी अंदर जाता है?",
      bn: "কোন পেলোডটি তাপমাত্রা মাপতে চাঁদের মাটির ~১০ সেমি গভীরে যায়?"
    },
    opts: {
      en: ["ILSA", "SHAPE", "ChaSTE", "RAMBHA-LP"],
      hi: ["ILSA", "SHAPE", "ChaSTE", "RAMBHA-LP"],
      bn: ["ILSA", "SHAPE", "ChaSTE", "RAMBHA-LP"]
    },
    ans: 2,
    exp: {
      en: "ChaSTE carries 10 RTD sensors + a heater penetrating ~100 mm into the lunar regolith (CONFIRMED).",
      hi: "ChaSTE में 10 RTD तापमान सेंसर और एक हीटर होता है (पुष्ट)।",
      bn: "ChaSTE-তে ১০টি RTD সেন্সর ও একটি হিটার রয়েছে (নিশ্চিত)।"
    }
  },
  {
    level: "general",
    q: {
      en: "How much does the Pragyan rover weigh, and how many wheels does it have?",
      hi: "प्रज्ञान रोवर का वज़न कितना है और इसमें कितने पहिए हैं?",
      bn: "প্রজ্ঞান রোভারের ওজন কত ও চাকা কয়টি?"
    },
    opts: {
      en: ["12 kg, 4 wheels", "26 kg, 6 wheels", "55 kg, 6 wheels", "10 kg, 8 wheels"],
      hi: ["12 kg, 4 पहिए", "26 kg, 6 पहिए", "55 kg, 6 पहिए", "10 kg, 8 पहिए"],
      bn: ["12 kg, ৪ চাকা", "26 kg, ৬ চাকা", "55 kg, ৬ চাকা", "10 kg, ৮ চাকা"]
    },
    ans: 1,
    exp: {
      en: "Pragyan weighs 26 kg, measures 917×750×397 mm, and uses a 6-wheel passive rocker-bogie suspension with a 50 W solar panel.",
      hi: "प्रज्ञान 26 kg का 6-पहिया रॉकर-बोगी रोवर है जिसमें 50 W सोलर पैनल है।",
      bn: "প্রজ্ঞান ২৬ কেজি ওজনের ৬ চাকার রকার-বগি রোভার, ৫০ W সোলার প্যানেলসহ।"
    }
  },
  {
    level: "engineering",
    q: {
      en: "What is the confirmed propellant tank volume of the Chandrayaan-3 Propulsion Module?",
      hi: "प्रोपल्शन मॉड्यूल के टाइटेनियम प्रोपेलेंट टैंकों की पुष्ट क्षमता कितनी है?",
      bn: "প্রপালশন মডিউলের টাইটানিয়াম ট্যাংকের নিশ্চিত আয়তন কত?"
    },
    opts: {
      en: ["2 × 470 L", "2 × 780 L", "4 × 200 L", "1 × 1,000 L"],
      hi: ["2 × 470 L", "2 × 780 L", "4 × 200 L", "1 × 1,000 L"],
      bn: ["2 × 470 L", "2 × 780 L", "4 × 200 L", "1 × 1,000 L"]
    },
    ans: 1,
    exp: {
      en: "Confirmed: PM uses 2 × 780 L Ti tanks (1,696.39 kg MMH+MON-3), whereas Vikram uses 2 × 470 L Ti tanks.",
      hi: "पुष्ट: PM में 2 × 780 L और विक्रम में 2 × 470 L टैंक होते हैं।",
      bn: "নিশ্চিত: PM-এ ২ × ৭৮০ L ও বিক্রমে ২ × ৪৭০ L ট্যাংক থাকে।"
    }
  },
  {
    level: "engineering",
    q: {
      en: "Which payload stays aboard the Propulsion Module in lunar orbit and observes Earth in 1.0–1.7 µm NIR?",
      hi: "कौन सा पेलोड प्रोपल्शन मॉड्यूल पर रहकर 1.0–1.7 µm में पृथ्वी का अध्ययन करता है?",
      bn: "কোন পেলোডটি প্রপালশন মডিউলে থেকে ১.০–১.৭ µm তরঙ্গদৈর্ঘ্যে পৃথিবী পর্যবেক্ষণ করে?"
    },
    opts: {
      en: ["APXS", "LASA", "SHAPE", "LIBS"],
      hi: ["APXS", "LASA", "SHAPE", "LIBS"],
      bn: ["APXS", "LASA", "SHAPE", "LIBS"]
    },
    ans: 2,
    exp: {
      en: "SHAPE (4.8 kg, ~25 W, 2.6° FOV, 2–4 nm spectral resolution) operates from lunar orbit aboard the PM.",
      hi: "SHAPE (4.8 kg, ~25 W, 2.6° FOV) चंद्र कक्षा से प्रोपल्शन मॉड्यूल पर काम करता है।",
      bn: "SHAPE (4.8 kg, ~25 W, 2.6° FOV) চাঁদের কক্ষপথে PM থেকে কাজ করে।"
    }
  },
  {
    level: "engineering",
    q: {
      en: "What is the Moon's surface gravitational acceleration used in our landing simulator?",
      hi: "हमारे मून लैंडिंग सिम्युलेटर में चाँद का गुरुत्वाकर्षण त्वरण कितना है?",
      bn: "আমাদের সিমুলেটরে চাঁদের অভিকর্ষজ ত্বরণ কত?"
    },
    opts: {
      en: ["9.81 m/s²", "3.72 m/s²", "1.62 m/s²", "0.55 m/s²"],
      hi: ["9.81 m/s²", "3.72 m/s²", "1.62 m/s²", "0.55 m/s²"],
      bn: ["9.81 m/s²", "3.72 m/s²", "1.62 m/s²", "0.55 m/s²"]
    },
    ans: 2,
    exp: {
      en: "Moon surface gravity is ~1.62 m/s² (about 1/6 of Earth's 9.81 m/s²).",
      hi: "चाँद का गुरुत्वाकर्षण ~1.62 m/s² है (पृथ्वी का लगभग छठा हिस्सा)।",
      bn: "চাঁদের অভিকর্ষজ ত্বরণ ~১.৬২ m/s² (পৃথিবীর প্রায় ছয় ভাগের এক ভাগ)।"
    }
  }
];
