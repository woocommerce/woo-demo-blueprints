<?php
/**
 * Register bundled images and connect them to imported Woo products.
 * This file is staged by a Blueprint and removes itself after a successful run.
 */
if ( ! defined( 'ABSPATH' ) || ! function_exists( 'wc_get_product' ) ) {
	throw new RuntimeException( 'WooCommerce must be active before media linking.' );
}

require_once ABSPATH . 'wp-admin/includes/image.php';

$map_path = WP_CONTENT_DIR . '/woo-demo-media-map.json';
$map      = json_decode( file_get_contents( $map_path ), true, 512, JSON_THROW_ON_ERROR );
$uploads  = wp_upload_dir();
$media_ids = array();

if ( ! empty( $uploads['error'] ) ) {
	throw new RuntimeException( 'Uploads directory unavailable: ' . $uploads['error'] );
}

// WXR imports the product posts and metadata, but Studio's importer does not
// restore WooCommerce's product type, category, visibility, or attribute terms.
$pending_terms = $map['terms'];
while ( $pending_terms ) {
	$next_terms = array();
	$progress = false;
	foreach ( $pending_terms as $term ) {
		$taxonomy = $term['taxonomy'];
		if ( ! taxonomy_exists( $taxonomy ) ) {
			throw new RuntimeException( 'Missing product taxonomy: ' . $taxonomy );
		}
		$parent_id = 0;
		if ( $term['parent'] !== '' ) {
			$parent = term_exists( $term['parent'], $taxonomy );
			if ( ! $parent ) {
				$next_terms[] = $term;
				continue;
			}
			$parent_id = (int) ( is_array( $parent ) ? $parent['term_id'] : $parent );
		}
		$existing = term_exists( $term['slug'], $taxonomy );
		if ( ! $existing ) {
			$created = wp_insert_term(
				$term['name'],
				$taxonomy,
				array( 'slug' => $term['slug'], 'parent' => $parent_id )
			);
			if ( is_wp_error( $created ) ) {
				throw new RuntimeException( 'Could not create ' . $taxonomy . '/' . $term['slug'] . ': ' . $created->get_error_message() );
			}
		}
		$progress = true;
	}
	if ( ! $progress ) {
		throw new RuntimeException( 'Could not resolve product term hierarchy.' );
	}
	$pending_terms = $next_terms;
}

foreach ( $map['media'] as $source_id => $image ) {
	$name = $image['file'] ?? '';
	if ( ! is_string( $name ) || ! preg_match( '/^[0-9]+-[A-Za-z0-9._-]+$/D', $name ) ) {
		throw new RuntimeException( 'Invalid bundled image filename.' );
	}
	$root = realpath( $uploads['basedir'] . '/woo-demo-import' );
	$file = $root ? realpath( $root . DIRECTORY_SEPARATOR . $name ) : false;
	if ( ! $file || ! is_file( $file ) || dirname( $file ) !== $root ) {
		throw new RuntimeException( 'Bundled image missing or outside the media directory.' );
	}
	$filetype = wp_check_filetype_and_ext( $file, $name );
	if ( empty( $filetype['type'] ) || ! in_array( $filetype['type'], array( 'image/jpeg', 'image/png', 'image/webp' ), true ) ) {
		throw new RuntimeException( 'Unsupported bundled image type.' );
	}

	$attachment_id = wp_insert_attachment(
		array(
			'post_mime_type' => $filetype['type'],
			'post_title'     => $image['title'],
			'post_status'    => 'inherit',
			'guid'           => $uploads['baseurl'] . '/woo-demo-import/' . rawurlencode( $image['file'] ),
		),
		$file,
		0,
		true
	);
	if ( is_wp_error( $attachment_id ) ) {
		throw new RuntimeException( 'Could not register image: ' . $attachment_id->get_error_message() );
	}
	$metadata = wp_generate_attachment_metadata( $attachment_id, $file );
	if ( is_array( $metadata ) ) {
		wp_update_attachment_metadata( $attachment_id, $metadata );
	}
	update_post_meta( $attachment_id, '_wp_attachment_image_alt', $image['alt'] );
	$media_ids[ (string) $source_id ] = (int) $attachment_id;
}

$parent_ids = array();
$parent_ids_by_slug = array();
$variation_parent_slugs = array();
$imported_entries = array();
foreach ( $map['entries'] as $entry ) {
	$post_id = 0;
	if ( ! empty( $entry['sku'] ) ) {
		$post_id = (int) wc_get_product_id_by_sku( $entry['sku'] );
	}
	if ( ! $post_id ) {
		$matches = get_posts(
			array(
				'post_type'        => $entry['type'],
				'post_status'      => 'any',
				'name'             => $entry['slug'],
				'numberposts'      => 2,
				'suppress_filters' => true,
			)
		);
		if ( count( $matches ) === 1 ) {
			$post_id = (int) $matches[0]->ID;
		}
	}
	if ( ! $post_id || get_post_type( $post_id ) !== $entry['type'] ) {
		throw new RuntimeException( 'Could not find imported ' . $entry['type'] . ': ' . $entry['slug'] );
	}

	$source_image_id = (string) $entry['image'];
	if ( ! isset( $media_ids[ $source_image_id ] ) ) {
		throw new RuntimeException( 'No bundled image for: ' . $entry['slug'] );
	}
	update_post_meta( $post_id, '_thumbnail_id', $media_ids[ $source_image_id ] );

	$imported_entries[ $post_id ] = $entry;

	if ( $entry['type'] === 'product' ) {
		$gallery_ids = array();
		foreach ( $entry['gallery'] as $source_gallery_id ) {
			$key = (string) $source_gallery_id;
			if ( ! isset( $media_ids[ $key ] ) ) {
				throw new RuntimeException( 'No gallery image for: ' . $entry['slug'] );
			}
			$gallery_ids[] = $media_ids[ $key ];
		}
		update_post_meta( $post_id, '_product_image_gallery', implode( ',', $gallery_ids ) );
		foreach ( $entry['terms'] as $taxonomy => $slugs ) {
			$term_ids = array();
			foreach ( $slugs as $slug ) {
				$found = term_exists( $slug, $taxonomy );
				if ( ! $found ) {
					throw new RuntimeException( 'Missing imported term: ' . $taxonomy . '/' . $slug );
				}
				$term_ids[] = (int) ( is_array( $found ) ? $found['term_id'] : $found );
			}
			$assigned = wp_set_object_terms( $post_id, $term_ids, $taxonomy, false );
			if ( is_wp_error( $assigned ) ) {
				throw new RuntimeException( 'Could not assign ' . $taxonomy . ' to ' . $entry['slug'] );
			}
		}
		$parent_ids[] = $post_id;
		$parent_ids_by_slug[ $entry['slug'] ] = $post_id;
	} else {
		$variation_parent_slugs[ $post_id ] = $entry['parent_slug'];
	}
}

foreach ( $variation_parent_slugs as $variation_id => $parent_slug ) {
	if ( ! isset( $parent_ids_by_slug[ $parent_slug ] ) ) {
		throw new RuntimeException( 'Missing imported variation parent: ' . $parent_slug );
	}
	$parent_id = $parent_ids_by_slug[ $parent_slug ];
	if ( (int) get_post_field( 'post_parent', $variation_id ) !== $parent_id ) {
		$updated = wp_update_post( array( 'ID' => $variation_id, 'post_parent' => $parent_id ), true );
		if ( is_wp_error( $updated ) || ! $updated ) {
			throw new RuntimeException( 'Could not attach variation to: ' . $parent_slug );
		}
	}
}

// WXR also bypasses WooCommerce's product lookup table. Populate it before
// syncing variable parents, whose stock status depends on child lookup rows.
wc_update_product_lookup_tables();
if ( get_option( 'woocommerce_product_lookup_table_is_generating' ) ) {
	foreach (
		array(
			'min_max_price', 'stock_quantity', 'sku', 'global_unique_id',
			'stock_status', 'average_rating', 'total_sales', 'downloadable',
			'virtual', 'onsale', 'tax_class', 'tax_status',
		) as $column
	) {
		wc_update_product_lookup_tables_column( $column );
	}
}

foreach ( $parent_ids as $post_id ) {
	wc_delete_product_transients( $post_id );
	$product = wc_get_product( $post_id );
	if ( ! $product ) {
		throw new RuntimeException( 'Could not load imported product: ' . $post_id );
	}
	if ( $product->is_type( 'variable' ) ) {
		WC_Product_Variable::sync( $post_id );
	}
	wc_delete_product_transients( $post_id );
}

foreach ( $imported_entries as $post_id => $entry ) {
	$product = wc_get_product( $post_id );
	if ( ! $product || $product->get_stock_status() !== $entry['stock_status'] ) {
		throw new RuntimeException( 'Wrong stock status after import: ' . $entry['slug'] );
	}
	if ( $entry['type'] === 'product' && $product->get_type() !== $entry['product_type'] ) {
		throw new RuntimeException( 'Wrong product type after import: ' . $entry['slug'] );
	}
}

foreach (
	array(
		'shop'       => 'woocommerce_shop_page_id',
		'cart'       => 'woocommerce_cart_page_id',
		'checkout'   => 'woocommerce_checkout_page_id',
		'my-account' => 'woocommerce_myaccount_page_id',
	) as $slug => $option
) {
	$page = get_page_by_path( $slug );
	if ( ! $page || $page->post_type !== 'page' ) {
		throw new RuntimeException( 'Missing imported store page: ' . $slug );
	}
	update_option( $option, $page->ID );
}

$products = (int) wp_count_posts( 'product' )->publish;
$variations = (int) wp_count_posts( 'product_variation' )->publish;
if ( $products !== (int) $map['expected']['products'] || $variations !== (int) $map['expected']['variations'] ) {
	throw new RuntimeException(
		sprintf(
			'Unexpected catalog counts: %d products, %d variations.',
			$products,
			$variations
		)
	);
}

// WooCommerce may generate a second Cart page during activation, even when
// the bundled Cart page already exists. Keep this starter site to four pages.
$duplicate_cart = get_page_by_path( 'cart-2' );
if (
	$duplicate_cart
	&& $duplicate_cart->post_type === 'page'
	&& $duplicate_cart->post_title === 'Cart'
	&& str_contains( $duplicate_cart->post_content, '<!-- wp:woocommerce/cart' )
) {
	wp_delete_post( $duplicate_cart->ID, true );
}
$draft_policy = get_page_by_path( 'refund_returns' );
if (
	$draft_policy
	&& $draft_policy->post_type === 'page'
	&& $draft_policy->post_status === 'draft'
	&& $draft_policy->post_title === 'Refund and Returns Policy'
) {
	wp_delete_post( $draft_policy->ID, true );
}

update_option( 'woocommerce_coming_soon', 'no' );
update_option( 'woocommerce_store_pages_only', 'no' );
flush_rewrite_rules();

unlink( $map_path );
unlink( __FILE__ );
