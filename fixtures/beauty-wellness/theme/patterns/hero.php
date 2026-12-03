<?php
/**
 * Title: Centered beauty hero
 * Slug: woo-demo-beauty-wellness/hero
 * Categories: featured
 * Description: A calm, centered introduction with one shop button.
 * Viewport width: 1440
 *
 * @package purple
 */
?>

<!-- wp:group {"align":"full","className":"demo-beauty-hero","layout":{"type":"constrained"}} -->
<div class="wp-block-group alignfull demo-beauty-hero">
<!-- wp:image {"url":"<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/hero.jpg","sizeSlug":"full","linkDestination":"none","align":"full","className":"demo-beauty-hero-image"} --><figure class="wp-block-image alignfull size-full demo-beauty-hero-image"><img src="<?php echo esc_url( get_stylesheet_directory_uri() ); ?>/assets/images/hero.jpg" alt="Beauty and wellness products arranged on a warm stone vanity"/></figure><!-- /wp:image -->
<!-- wp:group {"className":"demo-beauty-hero-content","layout":{"type":"constrained"}} --><div class="wp-block-group demo-beauty-hero-content">
<!-- wp:paragraph {"fontSize":"small"} --><p class="has-small-font-size">Beauty &amp; Wellness</p><!-- /wp:paragraph -->
<!-- wp:heading {"level":2,"fontSize":"xx-large"} --><h2 class="wp-block-heading has-xx-large-font-size">A simple everyday ritual</h2><!-- /wp:heading -->
<!-- wp:paragraph --><p>Face, body, and bath essentials arranged for a routine that feels easy to make your own.</p><!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} --><div class="wp-block-buttons"><!-- wp:button --><div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">Explore the collection</a></div><!-- /wp:button --></div><!-- /wp:buttons -->
</div><!-- /wp:group -->
</div><!-- /wp:group -->
