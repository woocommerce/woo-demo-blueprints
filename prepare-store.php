<?php
/**
 * Prepare WooCommerce global attributes before importing the product WXR.
 * This file is staged by a Blueprint and removes itself after a successful run.
 */
if ( ! defined( 'ABSPATH' ) || ! function_exists( 'wc_create_attribute' ) ) {
	throw new RuntimeException( 'WooCommerce must be active before store setup.' );
}

$setup_path = WP_CONTENT_DIR . '/woo-demo-store-setup.json';
$setup      = json_decode( file_get_contents( $setup_path ), true, 512, JSON_THROW_ON_ERROR );

foreach ( $setup['attributes'] as $attribute ) {
	$existing = wc_attribute_taxonomy_id_by_name( $attribute['slug'] );
	if ( $existing ) {
		continue;
	}
	$created = wc_create_attribute(
		array(
			'name'         => $attribute['name'],
			'slug'         => $attribute['slug'],
			'type'         => $attribute['type'],
			'order_by'     => $attribute['order_by'],
			'has_archives' => $attribute['has_archives'],
		)
	);
	if ( is_wp_error( $created ) ) {
		throw new RuntimeException( 'Could not create attribute ' . $attribute['slug'] . ': ' . $created->get_error_message() );
	}
}

delete_transient( 'wc_attribute_taxonomies' );
unlink( $setup_path );
unlink( __FILE__ );
