USE `mydb`;

INSERT INTO `mydb`.`Cuisine` (`cuisine_id`, `name`, `description`, `region`) VALUES
(1,  'Italian',        'Classic Italian cooking rooted in fresh, simple ingredients',         'Southern Europe'),
(2,  'Mexican',        'Bold and vibrant flavors using chilies, corn, and spices',            'North America'),
(3,  'Japanese',       'Precise and delicate cuisine emphasizing umami and seasonality',      'East Asia'),
(4,  'Indian',         'Rich and aromatic dishes built on layered spices and herbs',          'South Asia'),
(5,  'French',         'Refined techniques and sauces at the foundation of Western cooking',  'Western Europe'),
(6,  'Chinese',        'Diverse regional styles unified by wok cooking and bold sauces',      'East Asia'),
(7,  'Mediterranean',  'Heart-healthy dishes using olive oil, legumes, and fresh produce',    'Mediterranean Basin'),
(8,  'American',       'Comfort-driven cuisine influenced by many cultural traditions',       'North America');

INSERT INTO `mydb`.`Course` (`course_id`, `name`, `description`, `typical_order`) VALUES
(1, 'Appetizer',    'Small dishes served before the main meal to stimulate appetite',   1),
(2, 'Soup',         'Hot or cold liquid-based dishes typically served early in a meal', 2),
(3, 'Salad',        'Fresh vegetable or grain-based dishes served cold or at room temp', 3),
(4, 'Main Course',  'The primary and most substantial dish of a meal',                  4),
(5, 'Side Dish',    'Accompaniments served alongside the main course',                  5),
(6, 'Dessert',      'Sweet dishes served at the end of a meal',                         6),
(7, 'Beverage',     'Drinks served alongside or between courses',                       7);

INSERT INTO `mydb`.`Diet` (`diet_id`, `name`, `description`, `restrictions`) VALUES
(1, 'Vegan',        'Excludes all animal products including dairy and eggs',          'No meat, poultry, seafood, dairy, or eggs'),
(2, 'Vegetarian',   'Excludes meat and seafood but may include dairy and eggs',       'No meat, poultry, or seafood'),
(3, 'Gluten-Free',  'Excludes gluten-containing grains for medical or dietary needs', 'No wheat, barley, rye, or gluten-containing ingredients'),
(4, 'Dairy-Free',   'Excludes all milk-based products',                               'No milk, cheese, butter, cream, or dairy derivatives'),
(5, 'Keto',         'High-fat, low-carb diet designed to induce ketosis',             'No grains, sugar, starchy vegetables, or high-carb foods'),
(6, 'Paleo',        'Based on foods presumed available to early humans',              'No grains, legumes, dairy, refined sugar, or processed foods'),
(7, 'Halal',        'Permissible under Islamic dietary law',                          'No pork, alcohol, or non-Halal slaughtered meat'),
(8, 'Kosher',       'Prepared in accordance with Jewish dietary laws',                'No pork, shellfish, or mixing of meat and dairy');