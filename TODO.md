# TODO - Database seeding improvements (Farm2Direct)

- [ ] Update seed_product_images_and_reviews.py
  - [ ] Make product images more realistic (product pack mock)
  - [ ] Bias reviews heavily to 5-star
  - [ ] Include explicit ★ / 5★ star symbols in review titles/descriptions
  - [ ] Add generated “social-proof style” review photos to Review.photo for some reviews
  - [ ] Make helpful_count / verified_purchase more realistic
- [ ] Run management commands to seed and sanity-check
  - [ ] python manage.py seed_demo_data --reset false (if needed)
  - [ ] python manage.py seed_product_images_and_reviews --reviews-per-product 2 --images-per-product 2 --seed 123
- [ ] Validate in frontend (ProductDetail)
  - [ ] Confirm stars display as ★★★★★ from rating
  - [ ] Confirm review text contains star symbols
  - [ ] Confirm review photos exist in DB (even if not shown in UI yet)

