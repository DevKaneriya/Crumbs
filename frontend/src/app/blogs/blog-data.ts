// Single source of truth for all journal articles (used by the home page, the
// journal listing and the article page).

export type BlogBlock = string | { list: string[] };

export interface BlogPart {
  subHeader: string;
  content: BlogBlock[];
}

interface RawBlog {
  img: string;
  title: string;
  route: string;
  parts: BlogPart[];
}

export interface Blog extends RawBlog {
  category: BlogCategory;
  excerpt: string;
  readTime: number; // minutes
}

export type BlogCategory = 'Culture' | 'Wellness' | 'Gifting' | 'Guides';

export const BLOG_CATEGORIES: BlogCategory[] = ['Culture', 'Wellness', 'Gifting', 'Guides'];

const CATEGORY_BY_ROUTE: Record<string, BlogCategory> = {
  'story-behind-the-word-mukhwas': 'Culture',
  'health-benefits-of-mukhwas-ingredients': 'Wellness',
  'why-restaurants-serve-fennel-seeds-after-meals': 'Culture',
  'art-of-gifting-mukhwas': 'Gifting',
  'sugar-free-mukhwas-guide': 'Wellness',
  'story-of-paan-mukhwas': 'Culture',
  'how-to-store-mukhwas': 'Guides',
};

const RAW_BLOGS: RawBlog[] = [

    {
      img: "assets/blogs/blog1.webp",
      title: "The Story Behind the Word Mukhwas",
      route: "story-behind-the-word-mukhwas",
      parts: [
        {
          subHeader: '',
          content: [
            `When you think of Indian hospitality, one of the most delightful traditions 
          that comes to mind is the small bowl of colorful seeds and sweet mixes served after a hearty meal. 
          This humble treat is known as Mukhwas, a name that has been cherished in households, restaurants, 
          and festive gatherings across India.`,

            `But have you ever wondered where the word Mukhwas comes from and what it truly means? 
          Let’s explore the story behind it.`
          ]
        },
        {
          subHeader: '📖 Breaking Down the Word: Mukh + Was',
          content: [
            'The word Mukhwas is derived from two simple Hindi/Sanskrit-origin words:',
            {
              list: [
                'Mukh (मुख) – meaning mouth',
                'Vas (वास) – meaning smell, fragrance, or aroma'
              ]
            },
            `Put together, Mukhwas literally translates to “fragrance for the mouth” or “mouth freshener.” 
          This perfectly describes its role – a refreshing mixture that not only aids digestion but also leaves a pleasant aroma.`
          ]
        },
        {
          subHeader: '🌸 A Tradition Rooted in Culture',
          content: [
            'In ancient India, eating was never just about filling the stomach; it was a ritual that combined nourishment, digestion, and satisfaction.',
            {
              list: [
                'After meals, people were often offered fennel seeds (saunf), cardamom, or cloves to cleanse the palate.',
                'Over time, these evolved into flavored mixes with herbs, spices, seeds, sugar crystals, and even rose petals.',
                'This aromatic blend became known as Mukhwas, symbolizing both fresh breath and good hospitality.'
              ]
            },
            'In many Indian households today, offering Mukhwas after meals is considered a gesture of warmth and care for guests.'
          ]
        },
        {
          subHeader: '🌿 More Than Just Fresh Breath',
          content: [
            'While the name emphasizes freshness, Mukhwas is much more than a mouth freshener:',
            {
              list: [
                '<b>Digestive Aid:</b> Ingredients like fennel, ajwain, and sesame help improve digestion.',
                '<b>Cooling Effect:</b> Certain mixes use aniseed and menthol for a soothing aftertaste.',
                '<b>Festive Symbol:</b> Special versions with silver-coated seeds, saffron, or rose petals are served during weddings and festivals.'
              ]
            },
            'So, when we say “Mukhwas,” it isn’t just about freshening the mouth – it’s about ending a meal on a fragrant, flavorful, and healthy note.'
          ]
        },
        {
          subHeader: '✨ The Modern-Day Mukhwas',
          content: [
            'Today, the word Mukhwas is not just limited to tradition. Modern variations include:',
            {
              list: [
                'Sugar-free mukhwas for health-conscious consumers',
                'Chocolate and mint mukhwas for a fusion twist',
                'Luxury mukhwas jars for gifting in weddings, festivals, and corporate events'
              ]
            },
            'Despite the innovations, the essence of the word remains unchanged: Mukhwas is, and will always be, the fragrance for your mouth.'
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `The story behind the word Mukhwas is a reminder that sometimes the simplest words carry the richest cultural heritage. 
          It’s more than just an after-meal ritual—it’s a tradition that connects families, celebrates hospitality, and preserves the essence of Indian food culture.`,

            `So the next time you enjoy a spoonful of Mukhwas, remember—you’re not just freshening your mouth, 
          you’re carrying forward a centuries-old tradition wrapped in flavor and fragrance. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog2.webp",
      title: "Health Benefits of Mukhwas Ingredients",
      route: "health-benefits-of-mukhwas-ingredients",
      parts: [
        {
          subHeader: '',
          content: [
            `If you’ve ever been served a small bowl of colorful seeds after a meal in India, 
      you’ve enjoyed Mukhwas — a traditional mouth freshener with a rich heritage. 
      But Mukhwas is more than just a way to refresh your breath. 
      Behind those vibrant fennel seeds, sesame crunchies, rose petals, and tiny sugar-coated delights 
      lies a world of health benefits.`,

            `Let’s uncover the amazing health benefits of Mukhwas ingredients and why this age-old tradition is worth keeping alive.`
          ]
        },
        {
          subHeader: '🍃 1. Fennel Seeds (Saunf)',
          content: [
            {
              list: [
                '<b>Digestive Powerhouse:</b> Fennel seeds are widely known for easing digestion and reducing bloating.',
                '<b>Fresh Breath:</b> Their natural oils act as a breath freshener.',
                '<b>Rich in Antioxidants:</b> They help detoxify the body and support overall wellness.'
              ]
            },
            '👉 That’s why restaurants often serve fennel after meals — it’s a natural digestive aid!'
          ]
        },
        {
          subHeader: '🌱 2. Sesame Seeds (Til)',
          content: [
            {
              list: [
                '<b>Rich in Nutrients:</b> Packed with calcium, iron, and magnesium, sesame seeds are great for bone and heart health.',
                '<b>Good Fats:</b> They contain healthy fats that boost energy and improve skin health.',
                '<b>Hormonal Balance:</b> Especially beneficial for women, sesame seeds help regulate hormones naturally.'
              ]
            }
          ]
        },
        {
          subHeader: '🌸 3. Rose Petals (Gulkand or Dry Rose)',
          content: [
            {
              list: [
                '<b>Cooling Effect:</b> Rose petals soothe the stomach and reduce acidity.',
                '<b>Mood Enhancer:</b> Gulkand (sweetened rose petal preserve) is known in Ayurveda as a natural stress reliever.',
                '<b>Rich in Antioxidants:</b> Helps improve skin health and boosts immunity.'
              ]
            }
          ]
        },
        {
          subHeader: '🌿 4. Ajwain (Carom Seeds)',
          content: [
            {
              list: [
                '<b>Digestive Aid:</b> Carom seeds help relieve indigestion, acidity, and stomach discomfort.',
                '<b>Anti-Inflammatory:</b> Their natural compounds soothe internal inflammation.',
                '<b>Boosts Metabolism:</b> Ajwain is also linked to better fat metabolism.'
              ]
            }
          ]
        },
        {
          subHeader: '🌰 5. Cardamom (Elaichi)',
          content: [
            {
              list: [
                '<b>Freshens Breath Naturally:</b> Known as the “queen of spices,” cardamom leaves a sweet aroma in the mouth.',
                '<b>Detoxifying Agent:</b> Helps in flushing out toxins from the body.',
                '<b>Supports Heart Health:</b> Contains compounds that may reduce blood pressure and cholesterol.'
              ]
            }
          ]
        },
        {
          subHeader: '🍂 6. Cloves (Laung)',
          content: [
            {
              list: [
                '<b>Anti-Inflammatory:</b> Cloves contain eugenol, a powerful compound for pain relief and reducing inflammation.',
                '<b>Boosts Immunity:</b> Known for their antibacterial and antiviral properties.',
                '<b>Oral Health:</b> Traditionally used to strengthen gums and reduce bad breath.'
              ]
            }
          ]
        },
        {
          subHeader: '🥥 7. Coconut Flakes (often added in some Mukhwas blends)',
          content: [
            {
              list: [
                '<b>Good Fats & Fiber:</b> Keeps you full and supports digestion.',
                '<b>Energy Booster:</b> Provides instant natural energy.',
                '<b>Supports Immunity:</b> Contains lauric acid with antimicrobial benefits.'
              ]
            }
          ]
        },
        {
          subHeader: '✨ The Balanced Blend of Benefits',
          content: [
            'Mukhwas is not just a mouth freshener — it’s a digestive, detoxifier, and wellness booster rolled into one. By combining seeds, spices, and herbs, this traditional mix delivers:',
            {
              list: [
                '✅ Improved Digestion',
                '✅ Fresh Breath',
                '✅ Rich Source of Nutrients',
                '✅ Stress Relief & Relaxation',
                '✅ Support for Gut Health'
              ]
            }
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `The next time you take a spoonful of Mukhwas, remember you’re not just enjoying a flavorful after-meal treat — 
      you’re also giving your body a gentle boost of health. From fennel’s digestive magic to rose’s calming effect, 
      every ingredient adds its own unique benefit.`,

            `So, go ahead — savor the taste, embrace the tradition, and enjoy the health benefits of Mukhwas ingredients every day. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog3.webp",
      title: "Why Restaurants Always Serve Fennel Seeds After Meals",
      route: "why-restaurants-serve-fennel-seeds-after-meals",
      parts: [
        {
          subHeader: '',
          content: [
            `If you’ve dined at an Indian restaurant, you’ve probably noticed a small bowl of fennel seeds (saunf) served at the end of your meal. 
      Sometimes they’re plain, sometimes sugar-coated, and often mixed with colorful mukhwas. 
      But have you ever wondered why fennel seeds are such a common after-meal tradition?`,

            `The answer goes beyond taste — fennel seeds bring together culture, health, and hospitality in every spoonful.`
          ]
        },
        {
          subHeader: '🍃 1. Natural Digestive Aid',
          content: [
            'One of the main reasons fennel seeds are served after meals is their powerful effect on digestion. Fennel contains essential oils that:',
            {
              list: [
                'Stimulate the secretion of digestive enzymes',
                'Reduce bloating and gas',
                'Ease stomach cramps'
              ]
            },
            'This makes fennel the perfect way to end a heavy meal.'
          ]
        },
        {
          subHeader: '🌸 2. Instant Mouth Freshener',
          content: [
            `Fennel seeds have a naturally sweet, refreshing flavor. 
      Chewing them releases aromatic oils that leave your mouth feeling fresh and clean — 
      a simple, natural alternative to chewing gum or artificial mints.`,

            `Restaurants serve them to ensure guests leave with a pleasant aftertaste.`
          ]
        },
        {
          subHeader: '🌿 3. Cooling Effect on the Body',
          content: [
            `In Ayurveda, fennel is known for its cooling properties. 
      After spicy or oily food, chewing fennel helps balance the heat in the stomach and soothes acidity. 
      That’s why they’re a popular choice in Indian cuisine, where spices are abundant.`
          ]
        },
        {
          subHeader: '🍬 4. Sweet Ending Without Dessert',
          content: [
            `Many restaurants mix fennel with sugar-coated versions or colorful mukhwas blends. 
      This adds a touch of sweetness at the end of the meal, almost like a light dessert, without being heavy.`
          ]
        },
        {
          subHeader: '🧡 5. A Gesture of Hospitality',
          content: [
            'Beyond health, serving fennel seeds has become a symbol of care and tradition. Just as tea might be offered in other cultures, Indian restaurants use fennel as a way to:',
            {
              list: [
                'Honor tradition',
                'Show thoughtfulness toward guests',
                'Leave diners with a memorable final impression'
              ]
            }
          ]
        },
        {
          subHeader: '✨ The Science Behind the Tradition',
          content: [
            `Modern research supports what tradition has known for centuries: fennel seeds contain compounds like anethole that relax stomach muscles and aid digestion. 
      They’re also rich in antioxidants, fiber, and essential nutrients — making them a small but mighty superfood.`
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `The next time you’re offered a bowl of fennel seeds at a restaurant, remember — it’s not just about freshening your breath. 
      It’s about better digestion, cooling your body, and a touch of cultural tradition passed down through generations.`,

            `So, chew a spoonful, enjoy the flavor, and appreciate the thoughtful gesture — 
      because sometimes, the smallest rituals carry the biggest meaning. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog4.webp",
      title: "The Art of Gifting Mukhwas: A Guide for Every Occasion",
      route: "art-of-gifting-mukhwas",
      parts: [
        {
          subHeader: '',
          content: [
            `In India, a meal is never truly complete without something sweet and fragrant to end it.
          So it's no surprise that Mukhwas has become one of the most thoughtful gifts you can give —
          it is colourful, long-lasting, loved by every generation, and carries the warmth of Indian hospitality.`,

            `Whether it's a wedding, Diwali, a housewarming, or a corporate thank-you, here's how to pick
          the perfect Mukhwas gift for every occasion.`
          ]
        },
        {
          subHeader: '💍 Weddings & Engagements',
          content: [
            'Weddings are where Mukhwas truly shines. Families often serve it after the wedding feast and include it in return gifts.',
            {
              list: [
                '<b>Go festive:</b> Choose colourful mixes with rose petals, silver-coated saunf and sweet dhana dal.',
                '<b>Think in sets:</b> A box of 4–6 small jars lets guests try several flavours.',
                '<b>Personalise it:</b> Custom labels with the couple\'s names turn a simple jar into a keepsake.'
              ]
            },
            'Planning for a large guest list? Bulk and custom orders make it easy to match your wedding theme.'
          ]
        },
        {
          subHeader: '🪔 Diwali & Festivals',
          content: [
            'During Diwali, Raksha Bandhan and other festivals, Mukhwas is a welcome change from the usual box of sweets.',
            {
              list: [
                '<b>Mix sweet and digestive:</b> Pair a sweet mukhwas with a tangy churan — perfect after heavy festive meals.',
                '<b>Add something for kids:</b> Tiny, colourful candy-style mixes always win over the little ones.',
                '<b>Choose a ready combo:</b> Curated gift boxes save time when you are visiting many homes.'
              ]
            }
          ]
        },
        {
          subHeader: '🏡 Housewarmings & Dinner Invitations',
          content: [
            `Visiting someone's new home or joining them for dinner? A jar of Mukhwas is a graceful way to say
          thank you. It sits beautifully on the dining table and gets used after every meal —
          so your gift is remembered long after the visit.`
          ]
        },
        {
          subHeader: '💼 Corporate Gifting',
          content: [
            'Mukhwas makes an elegant, inclusive corporate gift because almost everyone can enjoy it.',
            {
              list: [
                '<b>Keep it premium:</b> Glass jars in a neat wooden or kraft box look classy on any desk.',
                '<b>Offer options:</b> Include a sugar-free variant for health-conscious colleagues.',
                '<b>Brand it:</b> Add your company name or a festive message on the box or label.'
              ]
            }
          ]
        },
        {
          subHeader: '🎁 Quick Tips for the Perfect Mukhwas Gift',
          content: [
            {
              list: [
                'Pick 3–4 contrasting flavours — sweet, tangy, paan and classic saunf.',
                'Choose airtight glass jars so the mix stays fresh and crunchy.',
                'Order early for weddings and festivals, especially for large quantities.',
                'Add a handwritten note — it makes even a small gift feel personal.'
              ]
            }
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `A gift of Mukhwas is a gift of tradition — a small way of wishing someone sweetness,
          good health and fresh beginnings. Explore our Gifts & Combos collection, or reach out to us
          for custom and bulk orders, and let your next gift carry a little fragrance of India. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog5.webp",
      title: "Sugar-Free Mukhwas: All the Tradition, None of the Sugar",
      route: "sugar-free-mukhwas-guide",
      parts: [
        {
          subHeader: '',
          content: [
            `For many of us, a spoonful of Mukhwas after a meal is a habit we grew up with.
          But as more people watch their sugar intake, a common question comes up:
          "Can I still enjoy Mukhwas without the sugar?"`,

            `The good news is — yes! Sugar-free Mukhwas keeps the flavour, fragrance and crunch of the
          classic after-meal treat, without the sugar coating. Here's what makes it different.`
          ]
        },
        {
          subHeader: '🍬 Where Does the Sugar in Mukhwas Come From?',
          content: [
            'Traditional Mukhwas gets most of its sweetness from a few familiar ingredients:',
            {
              list: [
                '<b>Sugar-coated saunf:</b> The bright, colourful fennel seeds are coated in sugar syrup.',
                '<b>Mishri:</b> Rock-sugar crystals add a sweet crunch.',
                '<b>Candied fruits and gulkand:</b> These add flavour, but also a good amount of sugar.'
              ]
            },
            'Sugar-free versions skip these and rely on the natural flavours of seeds and spices instead.'
          ]
        },
        {
          subHeader: '🌿 What Typically Goes Into Sugar-Free Mukhwas?',
          content: [
            {
              list: [
                '<b>Roasted fennel (saunf):</b> Naturally mildly sweet and aromatic.',
                '<b>Coriander seeds (dhana dal):</b> A gentle, nutty flavour with a satisfying crunch.',
                '<b>Ajwain, flax and sesame seeds:</b> Add depth, texture and a toasty aroma.',
                '<b>Cardamom and mint:</b> Give a cool, refreshing finish.'
              ]
            },
            'Roasting brings out the natural oils in the seeds, so the mix stays flavourful even without added sugar.'
          ]
        },
        {
          subHeader: '✅ Who Is It For?',
          content: [
            {
              list: [
                'Anyone cutting down on sugar as part of a healthier lifestyle.',
                'People who enjoy a more savoury, spice-forward after-meal taste.',
                'Guests at events where you want an option that suits everyone.',
                'Daily users who want to enjoy Mukhwas after every meal without extra sugar.'
              ]
            },
            `<b>A quick note:</b> sugar-free Mukhwas is a food, not a medicine. If you have diabetes or any
          other health condition, check the ingredient list and speak with your doctor about what suits you.`
          ]
        },
        {
          subHeader: '🥄 How to Enjoy It',
          content: [
            {
              list: [
                'Keep a small bowl on the dining table and take half a teaspoon after meals.',
                'Carry a small jar in your bag or car for a quick, natural mouth freshener.',
                'Pair it with a cup of tea — the spices complement chai beautifully.'
              ]
            }
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `Cutting down on sugar doesn't mean giving up a tradition you love. Sugar-free Mukhwas lets you
          keep the after-meal ritual alive — fresh, fragrant and full of flavour. Explore our Sugar Free
          collection to find your favourite. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog6.webp",
      title: "Paan Flavours Without the Paan: The Story of Paan Mukhwas",
      route: "story-of-paan-mukhwas",
      parts: [
        {
          subHeader: '',
          content: [
            `Few things are as iconic in Indian food culture as the paan. For centuries, a folded betel leaf
          filled with gulkand, coconut, fennel and fragrant spices has been the grand finale of feasts,
          weddings and royal banquets.`,

            `Today, that same unforgettable flavour comes in a simple spoonful — Paan Mukhwas.
          Let's look at how this favourite came to be.`
          ]
        },
        {
          subHeader: '🍃 A Royal Tradition',
          content: [
            'Paan has a long and colourful history in India:',
            {
              list: [
                'It was offered to guests as a mark of respect and hospitality.',
                'Royal courts had dedicated paan-makers who created elaborate, fragrant recipes.',
                'At weddings, paan symbolised good fortune and was often part of rituals.'
              ]
            },
            'Over time, the paan stall became a familiar sight on every street, serving everyone from families to late-night diners.'
          ]
        },
        {
          subHeader: '✨ From Leaf to Spoonful',
          content: [
            `Making a fresh paan takes time, skill and fresh leaves that wilt quickly. Paan Mukhwas captures
          the same flavours in a form that stays fresh for weeks and is easy to share. A typical paan mix brings together:`,
            {
              list: [
                '<b>Gulkand:</b> Sweet rose-petal preserve, the heart of a meetha paan.',
                '<b>Fennel and dhana dal:</b> For crunch and a refreshing aroma.',
                '<b>Coconut and cardamom:</b> Add richness and a fragrant finish.',
                '<b>Paan flavour:</b> Recreates the fresh, green taste of the betel leaf.'
              ]
            }
          ]
        },
        {
          subHeader: '🌸 Why Everyone Loves It',
          content: [
            {
              list: [
                '<b>Sweet and refreshing:</b> It feels like ending your meal with a meetha paan.',
                '<b>Convenient:</b> No leaves, no mess — just a spoonful whenever you like.',
                '<b>A style for every taste:</b> From sweet meetha paan to classic and chocolate twists — check each product\'s ingredient list to pick the one that suits you.',
                '<b>Perfect for gifting:</b> Its colourful look and festive flavour make it a hit in gift boxes.'
              ]
            }
          ]
        },
        {
          subHeader: '🥄 Ways to Enjoy Paan Mukhwas',
          content: [
            {
              list: [
                'Serve it in a small bowl after dinner parties and festive meals.',
                'Sprinkle a little sweet paan mix over vanilla ice cream or kulfi for a paan-flavoured dessert.',
                'Add it to a dessert platter alongside sweets and dry fruits.'
              ]
            }
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `Paan Mukhwas is a celebration of one of India's most loved traditions, made simple for everyday
          life. Every spoonful brings back the joy of a festive meal and the charm of the neighbourhood
          paan stall. Explore our Pan collection and treat yourself to a meetha ending. 🌿`
          ]
        }
      ]
    },
    {
      img: "assets/blogs/blog7.webp",
      title: "How to Store Mukhwas So It Stays Fresh and Crunchy",
      route: "how-to-store-mukhwas",
      parts: [
        {
          subHeader: '',
          content: [
            `There's nothing quite like the crunch of fresh Mukhwas. But leave the jar open for a few days
          and the seeds turn soft, the colours fade and the aroma disappears.`,

            `The good news? Keeping Mukhwas fresh is easy once you know a few simple tricks.`
          ]
        },
        {
          subHeader: '🫙 1. Use an Airtight Container',
          content: [
            {
              list: [
                '<b>Close it every time:</b> Air and moisture are the biggest enemies of crunch.',
                '<b>Glass is best:</b> Glass jars keep flavours pure and don\'t absorb smells.',
                '<b>Check the seal:</b> A good lid or rubber gasket makes a big difference.'
              ]
            }
          ]
        },
        {
          subHeader: '☀️ 2. Keep It Cool, Dry and Away from Sunlight',
          content: [
            {
              list: [
                'Store jars in a kitchen cabinet or pantry, away from the stove.',
                'Avoid keeping them on a sunny windowsill — heat makes sugar coatings sticky and fades colours.',
                'Stay away from the sink and other damp spots.'
              ]
            }
          ]
        },
        {
          subHeader: '🥄 3. Always Use a Dry Spoon',
          content: [
            `It sounds simple, but even a few drops of water can make the whole jar clump together.
          Use a clean, completely dry spoon — and avoid dipping in with fingers.`
          ]
        },
        {
          subHeader: '❄️ 4. Should You Refrigerate Mukhwas?',
          content: [
            `Usually, there's no need. The fridge can add moisture and make the coating sticky.
          In very humid weather, though, you can keep a well-sealed jar in the fridge —
          just let it reach room temperature before opening so moisture doesn't form inside.`
          ]
        },
        {
          subHeader: '📦 5. Buy the Right Pack Size',
          content: [
            {
              list: [
                'Choose smaller packs if you only enjoy Mukhwas occasionally.',
                'Keep a small "daily" jar on the table and refill it from the larger pack.',
                'Always check the best-before date printed on the pack.'
              ]
            }
          ]
        },
        {
          subHeader: '🔍 How to Tell If Mukhwas Has Gone Stale',
          content: [
            {
              list: [
                'It feels soft or chewy instead of crunchy.',
                'The aroma is weak or smells musty.',
                'The pieces stick together in clumps.'
              ]
            },
            'If you notice any of these, it\'s time for a fresh jar.'
          ]
        },
        {
          subHeader: '🌺 Final Thoughts',
          content: [
            `A little care goes a long way. Store your Mukhwas in an airtight jar, in a cool and dry place,
          and use a dry spoon — and every spoonful will taste as fresh as the day you opened it. 🌿`
          ]
        }
      ]
    }


  ];


const stripHtml = (t: string) => t.replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim();

function wordsOf(b: RawBlog): number {
  let text = b.title;
  for (const p of b.parts) {
    text += ' ' + p.subHeader;
    for (const c of p.content) text += ' ' + (typeof c === 'string' ? c : c.list.join(' '));
  }
  return stripHtml(text).split(' ').length;
}

function excerptOf(b: RawBlog): string {
  const first = b.parts.flatMap(p => p.content).find(c => typeof c === 'string') as string | undefined;
  const clean = stripHtml(first ?? '');
  return clean.length > 170 ? clean.slice(0, 167).replace(/\s+\S*$/, '') + '…' : clean;
}

export const BLOGS: Blog[] = RAW_BLOGS.map(b => ({
  ...b,
  category: CATEGORY_BY_ROUTE[b.route] ?? 'Culture',
  excerpt: excerptOf(b),
  readTime: Math.max(2, Math.round(wordsOf(b) / 200)),
}));
