---
tags: [blog, projects]
created: 2012-08-18T00:00
modified: 2014-07-09T00:00
place: Starobilsk, Ukraine
---

# Animepixels project

```http://animepixels.com```

Anime style image slideshow + image sharing + image search.

![animepixels.com v1](ap1.png)

![animepixels.com v1](ap2.png)

**UPD 2012-08-18**

Iteration 2:

- Fix bugs from iteration 1
- Improvements in admin interface
- Store images on Amazon S3
- Add tags, extend admin tools for image moderation
- Add an image search (by size, tag, date added) page

Iteration 3:

- Add ability to comment on images
- Add ability to subscribe to new images with specified tags
- Thematic days for the image stream

**UPD 2012-09-27**

Iteration 2 is completed. What was done:

- Fixes in html, css, js
- Show the loading state
- Daily statistics notifications via email
- Share lightbox
- Celery configuration in production
- Installed SMTP server in production
- Migrated from css to less
- CSS and JS minification
- Used Amazon S3 as image storage
- SEO optimisations
- Automatic backups

Iteration 3 - Advanced search (deadline: 2012-10-10):

- by size
- by proportion
- by title
- by tags
- by main color

Iteration 4 - Art collections

Iteration 5 - Socialization

**UPD 2012-12-15**

Added an image list page with endless pagination.

![animepixels.com v1, images list](ap3.png)

Next: search by size.

**UPD 2012-12-19**

Implemented the search by size:

![animepixels.com v1, search by size](ap4.png)

**UPD 2013-03-16**

The bettervps hosting is shutting down, so animepixels.com is now unavailable.
I am working on a new version of the site.
As for the new hosting, I selected digitalocean.com.

**UPD 2013-05-27**

animepixels.com is alive.

![animepixels.com v2](ap5.png)

I got the idea and implemented it in one day, it was cool.
For now, I use the vk api to obtain a list of images posted in my news feed, and then I just show them. Amazingly simple!

**UPD 2013-06-01**

My first chrome extension on [Chrome Web Store](https://chrome.google.com/webstore/detail/one-click-anime-pics/lljjmjlecbdchogfphdoccehefniihia).

**UPD 2013-07-23**

Filter by image proportions.

**UPD 2013-07-28**

A feedback form.

**UPD 2013-12-10**

The project is stopped, no new images will be added because I don't have free time to moderate them.

Images in the database: 46641

Moderated: 30982

A file with all moderated images (csv): [ap.csv.zip](ap.csv.zip).

**UPD 2014-03-29**

I have a lot of new ideas, and am now working on a new version.

**UPD 2014-04-02**

New version (3) in production.
For now I have a powerful dashboard for staff, a view for random, latest and last seen images.
Last seen images just start showing images from the page the user last saw.

**UPD 2014-04-05**

The new animepixels.com pagination looks nice on my tablet:

![animepixels.com v3](ap_android.png)

**UPD 2014-04-07**

Today I ran the migration that searches for identical images by size and color scheme. The result for new images: 2973 -> 3360 (-11%!).

**UPD 2014-04-12**

Search by tags/colors/size was implemented.

**UPD 2014-07-09**

```
Hey there,

We have booted your server from the recovery mode.

The guide is here: https://www.digitalocean.com/community/articles/how-to-recover-from-file-system-corruption-using-fsck-and-a-recovery-iso

It's very likely that this server is backdoored and cannot be recovered through normal means. This is a vulnerabillity that was always present with ElasticSearch but your server was recently a victim of this compromise. This issue is not isolated to DigitalOcean.

The changes made using the ElasticSearch link (http://bouk.co/blog/elasticsearch-rce/) we gave you won't be able to fix this problem, only prevent it from happening in the future.

Alternatively, you could also have the droplet simply destroyed.

Please let us know how you would like to proceed.

Thank you,
DigitalOcean Support
```
