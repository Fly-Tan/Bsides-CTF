$.ajax({
  url: "/api/filter",
  method: "POST",
  contentType: "application/json",
  data: JSON.stringify({ filter: { where: { ... } } })
});
