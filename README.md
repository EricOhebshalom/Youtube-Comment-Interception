# Youtube-Comment-Interception
This project intercepts a youtube comment and replaces it with "Haha. No comments will be made under my watch"

To use this, Make sure that your phone and computer are on the same wifi network. Also make sure that mitproxy is downloaded and trusted on your phone.

Then on your phone's wifi settings make the proxy server the IP address of your computer and port 8080. 

Then open a terminal in the folder downloaded and run the command _mitmdump -s yt_notify.py_

Finally, open a yotube video and post a comment. Refresh and it should be replaced with "Haha. No comments will be made under my watch"
