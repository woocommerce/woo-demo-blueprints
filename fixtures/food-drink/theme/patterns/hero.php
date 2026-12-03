<?php
/**
 * Title: Breakfast-table editorial hero
 * Slug: woo-demo-food-drink/hero
 * Categories: featured
 * Description: An editorial introduction beside a breakfast-table photograph.
 * Viewport width: 1440
 *
 * @package purple
 */
?>

<!-- wp:group {"align":"full","className":"demo-food-hero","backgroundColor":"theme-5","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignfull demo-food-hero has-theme-5-background-color has-background">
<!-- wp:columns {"align":"wide","verticalAlignment":"center","className":"demo-food-hero-columns"} -->
<div class="wp-block-columns alignwide are-vertically-aligned-center demo-food-hero-columns">
<!-- wp:column {"verticalAlignment":"center","width":"42%"} --><div class="wp-block-column is-vertically-aligned-center" style="flex-basis:42%">
<!-- wp:group {"className":"demo-food-hero-copy","layout":{"type":"constrained"}} --><div class="wp-block-group demo-food-hero-copy">
<!-- wp:paragraph {"fontSize":"small"} --><p class="has-small-font-size">Food &amp; Drink</p><!-- /wp:paragraph -->
<!-- wp:heading {"level":2,"fontSize":"xx-large"} --><h2 class="wp-block-heading has-xx-large-font-size">Good things for the table</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Coffee, tea, preserves, and pantry favorites gathered for slow mornings and shared meals.</p><!-- /wp:paragraph -->
<!-- wp:buttons --><div class="wp-block-buttons"><!-- wp:button --><div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">Shop the pantry</a></div><!-- /wp:button --></div><!-- /wp:buttons -->
</div><!-- /wp:group -->
</div><!-- /wp:column -->
<!-- wp:column {"verticalAlignment":"center","width":"58%"} --><div class="wp-block-column is-vertically-aligned-center" style="flex-basis:58%">
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/hero.jpg","sizeSlug":"full","linkDestination":"none","className":"demo-food-hero-image"} --><figure class="wp-block-image size-full demo-food-hero-image"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/hero.jpg" alt="Coffee, toast, jam, and pantry goods on a breakfast table"/></figure><!-- /wp:image -->
</div><!-- /wp:column -->
</div><!-- /wp:columns -->
</div><!-- /wp:group -->
