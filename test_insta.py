import instaloader
import sys

try:
    loader = instaloader.Instaloader()
    print('Instaloader initialized successfully')
    
    # Try to get a post by shortcode
    post_shortcode = 'CzQYEQPITVA'  # Example Instagram post shortcode
    print(f'Attempting to fetch post with shortcode: {post_shortcode}')
    
    post = instaloader.Post.from_shortcode(loader.context, post_shortcode)
    print(f'Post found: {post.owner_username} - {post.mediaid}')
    
    # Try to download the post
    print('Attempting to download post...')
    loader.download_post(post, target='test_download')
    print('Download completed successfully')
    
except Exception as e:
    print(f'Error: {str(e)}')
    print(f'Error type: {type(e).__name__}')