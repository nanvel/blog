---
tags: [blog, css, js]
created: 2012-11-25T00:00
place: Alchevs'k, Ukraine
---

# CSS and JS notes

## Fullscreen mode

Switch to fullscreen mode:
```js
var docElm = document.documentElement;
if (docElm.requestFullscreen) {
    docElm.requestFullscreen();
}
else if (docElm.mozRequestFullScreen) {
    docElm.mozRequestFullScreen();
}
else if (docElm.webkitRequestFullScreen) {
    docElm.webkitRequestFullScreen();
}
```

Exit fullscreen mode:
```js
if (document.exitFullscreen) {
    document.exitFullscreen();
}
else if (document.mozCancelFullScreen) {
    document.mozCancelFullScreen();
}
else if (document.webkitCancelFullScreen) {
    document.webkitCancelFullScreen();
}
```

## Unselectable text

```css
.uselectable {
    -webkit-user-select: none; /* Chrome/Safari */
    -moz-user-select: none; /* Firefox */
    -ms-user-select: none; /* IE10+ */

    /* Rules below not implemented in browsers yet */
    -o-user-select: none;
    user-select: none;
}
```

## Remove outline

```css
a {
    outline: none;
}
/* for buttons in firefox */
button::-moz-focus-inner {
    border: 0;
}
```

## Remove outline for a button

```js
$('button').focus(function(){
    $(this).blur();
})
```

## Place one image over another

html:
```html
<div class="container">
    <img src="http://host/img1.png" class="back">
    <img src="http://host/img2.png" class="front">
</div>
```

css:
```css
.container {
    position: relative;
    top: 0;
    left: 0;
}
.back {
    position: relative;
    top: 0;
    left: 0;
}
.front {
    position: absolute;
    top: 30px;
    left: 70px;
}
```

## Prevent IE from entering compatibility mode

```html
<meta http-equiv="X-UA-Compatible" content="IE=8" />
```

## Disable autocomplete

```html
<input type="text" autocomplete="off">
```

## Open a link in a new tab

```js
window.open(url, '_blank');
window.focus();
```

## Check that the browser is Chrome

```js
var is_chrome = /chrome/.test(navigator.userAgent.toLowerCase()
```

## Submit a form in a new tab

```html
<form target="_blank">...</form>
```
