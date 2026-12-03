<?php
/**
 * Load the child theme's front-end and editor styles.
 *
 * @package woo-demo-beauty-wellness
 */

function woo_demo_beauty_wellness_enqueue_styles() {
	wp_enqueue_style(
		'woo-demo-beauty-wellness',
		get_stylesheet_uri(),
		array(),
		filemtime( get_stylesheet_directory() . '/style.css' )
	);
}
add_action( 'wp_enqueue_scripts', 'woo_demo_beauty_wellness_enqueue_styles' );
add_action( 'enqueue_block_editor_assets', 'woo_demo_beauty_wellness_enqueue_styles' );
add_action( 'after_setup_theme', function() { add_editor_style( 'style.css' ); } );
