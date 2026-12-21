fetch(`/video/seek-preview/${encodeURIComponent(video.id)}`, {
  method: "GET",
  headers: {
    "X-Seek-Start": String(start),
    "X-Seek-End": String(end)
  },
  ...
});
