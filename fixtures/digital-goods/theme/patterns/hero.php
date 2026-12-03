<?php
/**
 * Title: Digital product-preview hero
 * Slug: woo-demo-digital-goods/hero
 * Categories: featured
 * Description: An introduction beside a collage of digital product previews.
 * Viewport width: 1440
 *
 * @package purple
 */
?>

<!-- wp:group {"align":"full","className":"demo-digital-hero","backgroundColor":"theme-5","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignfull demo-digital-hero has-theme-5-background-color has-background">
<!-- wp:columns {"align":"wide","verticalAlignment":"center","className":"demo-digital-hero-columns"} -->
<div class="wp-block-columns alignwide are-vertically-aligned-center demo-digital-hero-columns">
<!-- wp:column {"verticalAlignment":"center"} --><div class="wp-block-column is-vertically-aligned-center">
<!-- wp:group {"className":"demo-digital-hero-copy","layout":{"type":"constrained"}} --><div class="wp-block-group demo-digital-hero-copy">
<!-- wp:paragraph {"fontSize":"small"} --><p class="has-small-font-size">Digital Goods</p><!-- /wp:paragraph -->
<!-- wp:heading {"level":2,"fontSize":"xx-large"} --><h2 class="wp-block-heading has-xx-large-font-size">Make space for your ideas</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Printables, templates, and graphics to preview for your next creative project.</p><!-- /wp:paragraph -->
<!-- wp:buttons --><div class="wp-block-buttons"><!-- wp:button --><div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">Explore the shop</a></div><!-- /wp:button --></div><!-- /wp:buttons -->
</div><!-- /wp:group -->
</div><!-- /wp:column -->
<!-- wp:column {"verticalAlignment":"center"} --><div class="wp-block-column is-vertically-aligned-center">
<!-- wp:group {"className":"demo-digital-gallery","layout":{"type":"default"}} --><div class="wp-block-group demo-digital-gallery">
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-1.jpg","sizeSlug":"full","linkDestination":"none","className":"demo-digital-primary"} --><figure class="wp-block-image size-full demo-digital-primary"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-1.jpg" alt="Weekly desk planner preview"/></figure><!-- /wp:image -->
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-2.jpg","sizeSlug":"full","linkDestination":"none"} --><figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-2.jpg" alt="Client brief template preview"/></figure><!-- /wp:image -->
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-3.jpg","sizeSlug":"full","linkDestination":"none"} --><figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-3.jpg" alt="Botanical art print preview"/></figure><!-- /wp:image -->
</div><!-- /wp:group -->
</div><!-- /wp:column -->
</div><!-- /wp:columns -->
</div><!-- /wp:group -->
