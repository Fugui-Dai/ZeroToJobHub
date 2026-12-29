/* ZeroToJobHub shared illustration lightbox script. */
(function(){
  var lb=document.getElementById("ztjhIllusLb");
  var im=document.getElementById("ztjhIllusLbImg");
  var cp=document.getElementById("ztjhIllusLbCap");
  if(!lb||!im||!cp||lb.dataset.bound)return;
  lb.dataset.bound="1";
  document.querySelectorAll(".ztjh-illus-card[data-ztjh-zoom]").forEach(function(el){
    el.addEventListener("click",function(){
      im.src=el.getAttribute("data-ztjh-zoom")||"";
      cp.textContent=el.getAttribute("data-ztjh-cap")||"";
      lb.classList.add("open");
    });
  });
  lb.addEventListener("click",function(){lb.classList.remove("open");im.src="";});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&lb.classList.contains("open")){lb.classList.remove("open");im.src="";}});
})();
