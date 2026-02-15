"""Message constants used across the application"""


class MESSAGES:
    """Response messages"""
    
    # Auth & User
    USER_ALREADY_EXISTS = 'Email already registered'
    USER_DATA_NOT_VALID = 'User data not entered properly'
    SUCCESSFULLY_SIGN_UP = 'You have signed up successfully'
    USER_NOT_FOUND = "User not found or access is restricted"
    OTP_EXPIRED = 'Your OTP has expired. Please request a new one'
    INVALID_OTP = 'The OTP you entered is invalid'
    OTP_VERIFIED = 'OTP has been verified successfully'
    OTP_SENT = 'OTP has been sent successfully'
    PASSWORD_NOT_FOUND = 'Password not found in the system'
    USER_ACCOUNT_DELETED = 'Your account is deleted'
    USER_ACCOUNT_BLOCKED = 'Your account is blocked'
    OTP_VERIFICATION_REQUIRED = 'Your account is not verified. Please verify to proceed. An OTP has been sent to your registered email.'
    SIGN_IN_SUCCESSFULLY = 'You have signed in successfully'
    EMAIL_NOT_FOUND = 'Email address not found in the system'
    PASSWORD_SAME_AS_OLD = 'New password must be different from the old one'
    PASSWORD_UPDATED = 'Your password has been updated successfully'
    PASSWORD_MISMATCH = 'Current password is incorrect'
    SIGN_OUT_SUCCESSFULLY = 'You have successfully logout'
    USER_UNBLOCKED = 'Your account has been unblocked'
    PROFILE_FETCHED = 'Profile fetched successfully'

    # Books
    BOOK_CREATED_SUCCESS = 'Book created successfully'
    BOOKS_FETCHED_SUCCESS = 'Books fetched successfully'
    BOOK_FETCHED_SUCCESS = 'Book fetched successfully'
    BOOK_UPDATED_SUCCESS = 'Book updated successfully'
    BOOK_DELETED_SUCCESS = 'Book deleted successfully'
    BOOK_NOT_FOUND = 'Book not found'

    # Reviews
    REVIEW_CREATED_SUCCESS = 'Review created successfully'
    REVIEWS_FETCHED_SUCCESS = 'Reviews fetched successfully'
    REVIEW_FETCHED_SUCCESS = 'Review fetched successfully'
    REVIEW_UPDATED_SUCCESS = 'Review updated successfully'
    REVIEW_DELETED_SUCCESS = 'Review deleted successfully'
    REVIEW_NOT_FOUND = 'Review not found'

    # Tags
    TAG_CREATED_SUCCESS = 'Tag created successfully'
    TAGS_FETCHED_SUCCESS = 'Tags fetched successfully'
    TAG_FETCHED_SUCCESS = 'Tag fetched successfully'
    TAG_UPDATED_SUCCESS = 'Tag updated successfully'
    TAG_DELETED_SUCCESS = 'Tag deleted successfully'
    TAG_NOT_FOUND = 'Tag not found'
    DUPLICATE_TAG = 'Tag already exists'
    
    # Posts
    POST_CREATED_SUCCESS = 'Post created successfully'
    POST_FETCHED_SUCCESS = 'Post fetched successfully'
    POST_NOT_FOUND = 'Post not found'
    POST_DELETED_SUCCESS = 'Post deleted successfully'
    POST_UPDATED_SUCCESS = 'Post updated successfully'
    UNAUTHORIZED = 'You are not authorized to perform this action'
    POST_LIKED_SUCCESS = 'Post liked successfully'
    POST_UNLIKED_SUCCESS = 'Post unliked successfully'
    POST_COMMENTED_SUCCESS = 'Post commented successfully'
    POST_COMMENT_DELETED_SUCCESS = 'Comment deleted successfully'
    POST_COMMENT_UPDATED_SUCCESS = 'Comment updated successfully'
    LIKES_POSTS_FETCHED_SUCCESS = 'Post likes fetched successfully'
    COMMENTS_FETCHED_SUCCESS = 'Post comments fetched successfully'
    POST_REPORTED_SUCCESS = 'Post reported successfully'
    
    # Stories
    STORIES_FETCHED_SUCCESS = 'Stories fetched successfully'
    STORY_VIEWED_SUCCESS = 'Story viewed successfully'
    STORY_FETCHED_SUCCESS = 'Story fetched successfully'
    
    # Profile
    BASIC_PROFILE_UPDATE = 'Your profile has been updated successfully'
    REASON_FETCHED_SUCCESS = 'Reasons fetched successfully'
    ONLINE_STATUS_UPDATED = 'Your online status has been updated successfully'
    REASON_CREATED_SUCCESS = 'Reason created successfully'
    PROFILE_GET = 'User profile fetched successfully'
    INVALID_CREDENTIALS = "Invalid email or password"
    USERS_FOUND = 'Users profile fetched successfully'
    USERNAME_TAKEN = 'Username already taken'
    USERNAME_AVAILABLE = 'Username available'
    
    # Transcripts/Data
    DATA_ADDED_SUCCESS = 'Transcript uploaded successfully'
    DATA_FETCHED = 'Transcripts fetched successfully'
    DATA_RETRIEVED_SUCCESS = 'Transcript retrieved successfully'
    DATA_NOT_FOUND = 'Transcript not found'
    DATA_DELETED_SUCCESS = 'Transcript deleted successfully'
    DATA_UPDATED_SUCCESS = 'Transcript updated successfully'
    NO_FIELDS_TO_UPDATE = 'No valid fields provided to update'
    UPDATE_FAILED = 'Transcript could not be uploaded'
    INVALID_STATUS = 'Provided transcript status is invalid'
    STATUS_UPDATED = 'Transcript status updated successfully'
    UPLOAD_LIMIT_REACHED = "Upload limit reached."
    
    # Follow/Relationships
    CANNOT_FOLLOW_SELF = 'You cannot follow yourself'
    INTEREST_CREATED_SUCCESS = 'Interest created successfully'
    INTEREST_FETCHED_SUCCESS = 'Interests fetched successfully'
    FOLLOW_NOT_FOUND = 'Follow relationship not found'
    FOLLOWERS_FETCHED_SUCCESS = 'Followers fetched successfully'
    REQUESTS_FETCHED_SUCCESS = 'Requests fetched successfully'
    REQUEST_ACCEPTED_SUCCESS = 'Request accepted successfully'
    REQUEST_REJECTED_SUCCESS = 'Request rejected successfully'
    INVALID_TYPE = 'Invalid type provided'
    ALREADY_FOLLOWING = 'You are already following this user'
    REQUEST_CANCELLED_SUCCESS = 'Request cancelled successfully'
    REQUEST_NOT_FOUND = 'Request not found'
    USER_DONT_HAVE_REFRESH_TOKEN = 'User does not have a refresh token'
    
    # Notifications
    NOTIFICATION_FETCHED = 'Notifications fetched successfully'
    NOTIFICATION_UPDATED = 'Notification updated successfully'
    NOTIFICATION_NOT_FOUND = 'Notification not found'
    DELETE_NOTIFICATION = 'Notification deleted successfully'
    ALL_NOTIFICATIONS_MARKED_READ = 'All notifications marked as read'
    
    # Chat Messages
    CHAT_CREATED_SUCCESS = 'Chat created successfully'
    CHAT_HEAD_CREATED = 'Chat head created successfully'
    USER_CHATS_FETCHED = 'User chats fetched successfully'
    CHATS_FETCHED_SUCCESS = 'Chats fetched successfully'
    CHAT_DELETED_SUCCESS = 'Chat deleted successfully'
    CHAT_RESTORED_SUCCESS = 'Chat restored successfully'
    CHAT_NOT_FOUND = 'Chat not found'
    MESSAGE_SENT_SUCCESS = "Message sent successfully"
    MESSAGES_FETCHED_SUCCESS = 'Messages fetched successfully'
    CHAT_FETCHED_SUCCESS = 'Chat messages fetched successfully'
    SENDER_NOT_PART_OF_CHAT = 'Sender is not part of the chat'
    
    # Comments
    COMMENT_NOT_FOUND = 'Comment not found'
    
    # Summary Messages
    ALREADY_EXISTS = "Summary preferences already exist."
    SUMMARY_NOT_FOUND = 'Summary preferences not found'
    SUMMARY_FETCHED_SUCCESS = 'Summary preferences fetched successfully'
    SUMMARY_UPDATED_SUCCESS = 'Summary preferences updated successfully'
    SUMMARY_LIMIT_REACHED = "Transcript Summaries limit reached."
    
    # Business
    BUSINESS_CREATED = 'Business created successfully'
    BUSINESSES_FETCHED = 'Businesses fetched successfully'
    
    # Categories
    CATEGORY_CREATED_SUCCESS = 'Category created successfully'
    CATEGORY_FETCHED_SUCCESS = 'Categories fetched successfully'
    
    # Alumni
    GET_ALUMNI = 'Alumni fetched successfully'
    MAKE_ALUMNI = 'Alumni made successfully'
    
    # Generic
    INVALID_PARAMETERS = 'Required parameters are missing or invalid'
    EXCEPTION = 'Something went wrong. Please try again later'
    PERMISSION_DENIED = 'You do not have permission to perform this action'

