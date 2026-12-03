"""Build the curated labelled dataset for the capstone project.

Generates data/sample_reviews.csv with 360 realistic customer-feedback
reviews, balanced 120/120/120 across Positive / Neutral / Negative.
Domains: e-commerce products, services, food delivery.

Reviews are assembled from curated template banks + domain noun slots so
each row reads like real feedback (not a repeated sentence). Random seed
is fixed so the file is reproducible.
"""
import csv
import random
from pathlib import Path

random.seed(42)

PRODUCTS = [
    "wireless headphones", "smartphone", "running shoes", "bluetooth speaker",
    "laptop", "kitchen mixer", "wrist watch", "backpack", "coffee maker",
    "electric kettle", "air fryer", "gaming mouse", "sunglasses",
    "water bottle", "table lamp", "phone case", "t-shirt", "sandals",
    "pressure cooker", "ceiling fan",
]
SERVICES = [
    "customer support", "delivery service", "installation service",
    "return process", "refund process", "booking experience",
    "salon service", "repair service", "internet connection",
    "food delivery", "grocery delivery", "cab ride",
]
FOODS = [
    "biryani", "pizza", "burger", "pasta", "dosa", "sandwich",
    "fried chicken", "noodles", "thali", "dessert", "milkshake",
    "paneer curry", "veg rolls", "ice cream",
]

POSITIVE = [
    "Absolutely love the {item}! Excellent quality and works perfectly. Highly recommended to everyone.",
    "The {item} exceeded my expectations. Great value for money and super fast delivery.",
    "Very happy with my purchase. The {item} is amazing and I will definitely buy again.",
    "Outstanding product! The {item} is well built, looks premium and performs brilliantly.",
    "Best {item} I have ever bought. Quality is top notch and the packaging was excellent.",
    "I am really impressed with the {item}. It works flawlessly and the price is very reasonable.",
    "Fantastic experience! The {item} arrived quickly and is exactly as described. Five stars!",
    "Superb quality and great service. The {item} is worth every rupee. Very satisfied customer.",
    "The {item} is brilliant. Easy to use, durable and looks great. Would recommend to my friends.",
    "Delighted with the {item}! Delivery was quick, product is genuine and works perfectly.",
    "Wonderful {item}. Exceeded all expectations and the customer support was very helpful.",
    "I love this {item} so much. Great build quality, beautiful design and very easy to use.",
    "Excellent {item} at a great price. Delivery was on time and the product is superb.",
    "Perfect purchase. The {item} is exactly what I wanted and the quality is outstanding.",
    "Highly satisfied! The {item} works great and the service was smooth from start to finish.",
    "The {item} is fantastic value. Sturdy, reliable and looks much more expensive than it is.",
    "Great product and great service. The {item} arrived in perfect condition and works flawlessly.",
    "I am very pleased with the {item}. Quality is excellent and it does everything promised.",
    "Awesome {item}! Quick delivery, neat packaging and the product itself is just superb.",
    "The {item} is really good. Comfortable to use, well designed and totally worth the price.",
    "Thank you for the wonderful {item}. It works perfectly and I am very happy with it.",
    "Premium quality {item}. Very durable, stylish and the performance is outstanding.",
    "The {item} is a delight to use. Fast delivery, genuine product and excellent support.",
    "Very good {item}. Strong build, nice finish and works exactly as advertised.",
    "Loved the {item} from day one. No complaints at all, everything is perfect.",
    "The {item} is excellent. Worth the money and the delivery was surprisingly fast.",
    "Brilliant {item} and brilliant service. I will surely order again very soon.",
    "The {item} is just perfect for my needs. Easy setup, great quality, highly recommended.",
    "Super happy with this {item}. It feels premium and works without any issues.",
    "The {item} is amazing value for money. Quality, packaging and delivery all excellent.",
]

NEGATIVE = [
    "Very disappointed with the {item}. Poor quality and it stopped working within a week.",
    "Worst purchase ever. The {item} arrived damaged and the seller is not responding at all.",
    "Terrible experience. The {item} is defective and customer support was extremely rude.",
    "The {item} is a complete waste of money. Broke on the second day and no refund given.",
    "Very bad quality. The {item} looks cheap, feels cheap and does not work properly.",
    "I regret buying this {item}. It is faulty, the delivery was late and nobody helps.",
    "Awful product. The {item} stopped working after two days. Do not buy this, total fraud.",
    "Extremely poor service. The {item} never arrived and my refund is still pending after a month.",
    "The {item} is damaged and dirty. Packaging was torn and the product looks used.",
    "Horrible experience overall. The {item} is not as described and the quality is very bad.",
    "Useless {item}. It heats up, makes noise and the battery dies within an hour.",
    "Very unhappy. The {item} came with missing parts and the seller refuses to replace it.",
    "Pathetic quality. The {item} broke within a week and the warranty claim was rejected.",
    "Worst {item} I have used. Smells bad, feels flimsy and completely not worth the price.",
    "The {item} is a scam. Different product delivered and no response from customer care.",
    "Terrible {item}. Delivery took two weeks and the product was already damaged on arrival.",
    "I hate this {item}. It is uncomfortable, poorly made and the colour faded in a week.",
    "Bad experience. The {item} is overpriced for such low quality and the service is worse.",
    "The {item} stopped working on day one. Very frustrating and the return process is a nightmare.",
    "Poorly packed and poorly made. The {item} arrived broken and the replacement never came.",
    "Disgusting quality. The {item} is defective and the support team keeps ignoring my calls.",
    "Never buying this {item} again. It is unreliable, slow and the build quality is terrible.",
    "The {item} is totally useless. It does not do what was promised and support is unhelpful.",
    "Very disappointed. The {item} is faulty and I had to fight for weeks to get a refund.",
    "Cheap and broken. The {item} fell apart within days and the seller blocked my number.",
    "The {item} is a big letdown. Late delivery, damaged product and zero customer support.",
    "Annoying product. The {item} keeps crashing and the manual is impossible to understand.",
    "I want my money back. The {item} is defective, smelly and nothing like the pictures.",
    "Terrible value. The {item} is low quality, overpriced and the delivery was a mess.",
    "The {item} is not worth it at all. Broke quickly, poor finish and bad after-sales service.",
]

NEUTRAL = [
    "The {item} is okay for the price. Nothing special but it does the basic job.",
    "Average product. The {item} works fine but the quality could have been better.",
    "The {item} is decent. Not great, not bad — it serves the purpose for now.",
    "It is fine. The {item} does what it says, though the delivery took a bit long.",
    "The {item} is alright. Some features are good, some are average. Overall acceptable.",
    "Neither happy nor unhappy. The {item} works as expected but nothing impressive.",
    "The {item} is okay. Build quality is average and the performance is acceptable.",
    "Mediocre experience. The {item} is usable but I expected a little more for the price.",
    "The {item} is fine for daily use. No major issues, but also nothing outstanding.",
    "Average {item}. Delivery was on time, product is okay, packaging could be better.",
    "The {item} is satisfactory. It works, but the design feels a bit outdated.",
    "It is an okay product. The {item} meets basic needs, nothing more, nothing less.",
    "The {item} is decent value. Some parts feel cheap but it works well enough.",
    "Not bad, not great. The {item} is functional and the service was average.",
    "The {item} is acceptable. Quality is moderate and it does the job reasonably well.",
    "The {item} is fine. I have used it for a week and it works, no complaints so far.",
    "Average quality {item}. Works okay for the price, though the finish is basic.",
    "The {item} is okay overall. Delivery was average and the product is as described.",
    "It works. The {item} is neither excellent nor poor, just an average product.",
    "The {item} is alright for now. Might be better options available at this price.",
    "Decent {item}. The quality is okay and the service was normal, nothing special.",
    "The {item} is passable. It does the basic job but I would not strongly recommend it.",
    "Mixed feelings. The {item} works fine but the packaging was poor and delivery slow.",
    "The {item} is acceptable for the price. Average build and average performance.",
    "It is a so-so product. The {item} is usable, but there is room for improvement.",
    "The {item} is fine. No wow factor, but no big problems either. Fair enough.",
    "Okay product. The {item} is functional and meets my basic requirements.",
    "The {item} is average. Good enough for occasional use, not for heavy daily use.",
    "Satisfactory {item}. Nothing exciting, but it works and the price is reasonable.",
    "The {item} is just okay. Delivery was fine, product is average, service is normal.",
]


# "Hard" templates — cross-class vocabulary (praise inside complaints,
# criticism inside praise, mixed feelings) so the task is not trivially
# separable. These make the evaluation honest and realistic.
HARD_POSITIVE = [
    "Delivery was late but the {item} itself is excellent and works perfectly. Worth the wait.",
    "The packaging was poor but the {item} is superb quality and I am very happy with it.",
    "Price is a bit high, but the {item} is outstanding and totally worth it.",
    "The {item} had a small scratch on arrival, yet it works flawlessly and I love it.",
    "Customer support took a day to reply, but the {item} is brilliant and I recommend it.",
    "Not the cheapest option, but the {item} is great quality and performs beautifully.",
    "The {item} is a little heavy, but the build quality is excellent and it works great.",
    "Setup was confusing at first, but once done the {item} is fantastic and easy to use.",
    "The colour is slightly different from the photo, but the {item} is still very good.",
    "Delivery took three days, but the {item} exceeded my expectations in every way.",
    "The {item} is good, though the manual is useless — the product itself is excellent.",
    "A bit noisy, but the {item} works perfectly and the quality is really impressive.",
    "The {item} is expensive, yet the performance and durability make it worth every rupee.",
    "The box was damaged but the {item} inside is perfect and I am delighted with it.",
    "The {item} is great. The delivery was slow but the product quality made up for it.",
]

HARD_NEGATIVE = [
    "The {item} looks nice but it stopped working within a week. Very disappointing.",
    "Delivery was fast, but the {item} itself is defective and completely useless.",
    "The {item} feels premium at first, but it broke in two days and support ignores me.",
    "Good packaging, bad product. The {item} is faulty and I want a refund immediately.",
    "The {item} is stylish but the quality is terrible and it does not work as promised.",
    "Customer support was polite, but the {item} is still broken and no replacement came.",
    "The {item} started well but now it heats up, makes noise and barely works at all.",
    "Nice design, poor performance. The {item} is slow, unreliable and overpriced.",
    "The {item} arrived on time, but it is damaged, dirty and nothing like the pictures.",
    "The price seemed fair, but the {item} is low quality and broke almost immediately.",
    "The {item} looks good in photos but in reality it is cheap, flimsy and defective.",
    "Fast delivery, but the {item} is the wrong colour, wrong size and poorly made.",
    "The {item} is easy to set up, but it stops working randomly and support is unhelpful.",
    "I liked the design of the {item}, but the battery dies in an hour and it overheats.",
    "The {item} was cheap, but it is still a waste of money — faulty and badly built.",
]

HARD_NEUTRAL = [
    "The {item} is good but the price feels a bit high for what you actually get.",
    "It is okay. The quality is good but the delivery was slow and packaging was average.",
    "The {item} works well, though the design is basic and the service was just average.",
    "Good product, bad timing. The {item} is fine but it arrived two days late.",
    "The {item} is decent, but some features are great and others are disappointing.",
    "It is fine overall. The {item} is good quality but the support was not very helpful.",
    "The {item} is nice, yet the battery life is average and the price is on the higher side.",
    "Works as promised, but the {item} feels a little cheap for the price I paid.",
    "The {item} is okay. Fast delivery, average product, and the quality is acceptable.",
    "Pretty good {item}, but the colour faded a little and the finish is just average.",
    "The {item} is fine for the price. Not excellent, not terrible — somewhere in between.",
    "It does the job. The {item} is good in some ways, average in others, nothing special.",
    "The {item} is usable and the service was fine, but I expected better build quality.",
    "Mixed experience. The {item} is good, but the delivery delay and packaging were poor.",
    "The {item} is acceptable. Quality is decent but the price and service are just average.",
]


def build():
    rows = []
    for templates, hard, label, slot_pool in [
        (POSITIVE, HARD_POSITIVE, "Positive", PRODUCTS + SERVICES + FOODS),
        (NEGATIVE, HARD_NEGATIVE, "Negative", PRODUCTS + SERVICES + FOODS),
        (NEUTRAL, HARD_NEUTRAL, "Neutral", PRODUCTS + SERVICES + FOODS),
    ]:
        all_templates = templates + hard
        for _ in range(120):
            template = random.choice(all_templates)
            item = random.choice(slot_pool)
            text = template.format(item=item)
            rows.append((text, label))
    random.shuffle(rows)
    out = Path(__file__).parent / "sample_reviews.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "sentiment"])
        w.writerows(rows)
    from collections import Counter
    print(out, "rows:", len(rows), Counter(l for _, l in rows))


if __name__ == "__main__":
    build()
