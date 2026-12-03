<?php
/**
 * Title: Category-led home hero
 * Slug: woo-demo-home-living/hero
 * Categories: featured
 * Description: An introduction followed by two featured home categories.
 * Viewport width: 1440
 *
 * @package purple
 */
?>

<!-- wp:group {"align":"full","className":"demo-home-hero","backgroundColor":"theme-5","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignfull demo-home-hero has-theme-5-background-color has-background">
<!-- wp:group {"align":"wide","className":"demo-home-intro","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignwide demo-home-intro">
<!-- wp:paragraph {"fontSize":"small"} --><p class="has-small-font-size">Home &amp; Living</p><!-- /wp:paragraph -->
<!-- wp:heading {"level":2,"fontSize":"xx-large"} --><h2 class="wp-block-heading has-xx-large-font-size">Make room for the everyday</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Warm lighting, useful objects, and inviting textures for the spaces you call home.</p><!-- /wp:paragraph -->
</div><!-- /wp:group -->
<!-- wp:columns {"align":"wide","className":"demo-home-tiles"} -->
<div class="wp-block-columns alignwide demo-home-tiles">
<!-- wp:column --><div class="wp-block-column">
<!-- wp:group {"className":"demo-home-tile","backgroundColor":"theme-1","layout":{"type":"constrained"}} --><div class="wp-block-group demo-home-tile has-theme-1-background-color has-background">
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-5.jpg","sizeSlug":"full","linkDestination":"custom","href":"<?php echo esc_url( home_url( '/product-category/furniture/' ) ); ?>"} --><figure class="wp-block-image size-full"><a href="<?php echo esc_url( home_url( '/product-category/furniture/' ) ); ?>"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-5.jpg" alt="Nesting oak side tables"/></a></figure><!-- /wp:image -->
<!-- wp:heading {"level":3,"fontSize":"x-large"} --><h3 class="wp-block-heading has-x-large-font-size"><a href="<?php echo esc_url( home_url( '/product-category/furniture/' ) ); ?>">Furniture</a></h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Thoughtful shapes for the rooms you live in.</p><!-- /wp:paragraph -->
</div><!-- /wp:group -->
</div><!-- /wp:column -->
<!-- wp:column --><div class="wp-block-column">
<!-- wp:group {"className":"demo-home-tile","backgroundColor":"theme-1","layout":{"type":"constrained"}} --><div class="wp-block-group demo-home-tile has-theme-1-background-color has-background">
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-2.jpg","sizeSlug":"full","linkDestination":"custom","href":"<?php echo esc_url( home_url( '/product-category/tabletop/' ) ); ?>"} --><figure class="wp-block-image size-full"><a href="<?php echo esc_url( home_url( '/product-category/tabletop/' ) ); ?>"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/product-2.jpg" alt="Stoneware dinner plate"/></a></figure><!-- /wp:image -->
<!-- wp:heading {"level":3,"fontSize":"x-large"} --><h3 class="wp-block-heading has-x-large-font-size"><a href="<?php echo esc_url( home_url( '/product-category/tabletop/' ) ); ?>">Tabletop</a></h3><!-- /wp:heading -->
<!-- wp:paragraph --><p>Everyday pieces worth setting out.</p><!-- /wp:paragraph -->
</div><!-- /wp:group -->
</div><!-- /wp:column -->
</div><!-- /wp:columns -->
</div><!-- /wp:group -->
