# Econometría aplicada | Movilidad y precipitación en Nueva York
# Desde la raíz: Rscript Codigo/analisis.R .   (R base, sin paquetes externos)
run_case <- function(root = ".") {
  ddir <- file.path(root, "Data")
  out <- file.path(root, "Resultados")
  dir.create(out, showWarnings=FALSE, recursive=TRUE)
  m <- read.csv(file.path(ddir,"mta.csv"), stringsAsFactors=FALSE)
  w <- read.csv(file.path(ddir,"noaa.csv"), stringsAsFactors=FALSE)
  h <- read.csv(file.path(ddir,"festivos.csv"), stringsAsFactors=FALSE)
  m$date <- as.Date(substr(m$date,1,10))
  w$date <- as.Date(w$DATE)
  calendar <- data.frame(date=seq(as.Date("2023-01-01"),as.Date("2026-10-31"),by="day"))
  stopifnot(!anyDuplicated(m[,c("date","mode")]), !anyDuplicated(w$date),
            setequal(unique(m$mode),c("Bus","Subway")))
  for (nm in c("PRCP","TMAX","TMIN","SNOW")) {
    at <- strsplit(w[[paste0(nm,"_ATTRIBUTES")]], ",", fixed=TRUE)
    qflag <- vapply(at,function(x) if (length(x)>1L) x[[2L]] else "",FUN.VALUE="")
    stopifnot(!any(nzchar(qflag)))
  }
  q <- reshape(m, timevar="mode", idvar="date", direction="wide")
  x <- merge(calendar,q,by="date",all.x=TRUE)
  x <- merge(x,w[,c("date","PRCP","SNOW","TMAX","TMIN")],by="date",all.x=TRUE)
  stopifnot(nrow(x)==1400, all(diff(x$date)==1), !anyNA(x),
            all(x$count.Subway>0), all(x$count.Bus>0), all(x$PRCP>=0), all(x$SNOW>=0),
            all(x$TMAX>=x$TMIN))
  x$dow <- factor(as.POSIXlt(x$date)$wday, levels=c(1:6,0),
                  labels=c("Lun","Mar","Mié","Jue","Vie","Sáb","Dom"))
  x$weekend <- as.integer(x$dow %in% c("Sáb","Dom"))
  x$month <- factor(format(x$date,"%Y-%m"))
  x$month_of_year <- factor(format(x$date,"%m"))
  x$year <- factor(format(x$date,"%Y"))
  x$holiday <- as.integer(x$date %in% as.Date(h$date))
  x$temp10 <- ((x$TMAX+x$TMIN)/2-15)/10
  x$snow <- as.integer(x$SNOW>0)
  x$extra <- as.integer(format(x$date,"%m-%d") %in% c("12-24","12-31") |
                x$date %in% (as.Date(h$date[h$name=="Thanksgiving Day"])+1))
  x$ys <- log(x$count.Subway); x$yb <- log(x$count.Bus); x$ratio <- x$ys-x$yb
  rains <- function(mm,k=10){
    factor(ifelse(mm<1,"dry",ifelse(mm<k,"light","heavy")),
      levels=c("dry","light","heavy"))
  }
  x$rain <- rains(x$PRCP)
  write.csv(x[,c("date","count.Subway","count.Bus","PRCP","SNOW","TMAX","TMIN",
               "dow","weekend","month","holiday","rain")],
            file.path(out,"base_diaria.csv"), row.names=FALSE, fileEncoding="UTF-8")
  # Newey–West HAC: Bartlett weights and n/(n-k) finite-sample scale.
  # Align residual scores on calendar days; gaps in sensitivity samples get score zero.
  hac <- function(f, dates, lag=7L) {
    X <- model.matrix(f)
    stopifnot(f$rank==NCOL(X),NROW(X)==length(dates),!anyDuplicated(dates))
    scores <- X*resid(f)
    ts <- matrix(0,NROW(x),NCOL(X))
    ts[match(dates,x$date),] <- scores
    core <- crossprod(ts)
    if(lag>0L) for(k in seq_len(lag)){
      gamma <- crossprod(ts[(1L+k):NROW(ts),,drop=FALSE],ts[seq_len(NROW(ts)-k),,drop=FALSE])
      core <- core + (1-k/(lag+1))*(gamma+t(gamma))
    }
    bread <- solve(crossprod(X))
    out <- (NROW(X)/(NROW(X)-NCOL(X)))*bread%*%core%*%bread
    dimnames(out) <- list(colnames(X),colnames(X))
    out
  }
  main <- "rain + dow + month + holiday + temp10 + I(temp10^2) + snow"
  simple <- function(y,z,form=main){lm(as.formula(paste(y,"~",form)),data=z)}
  term <- function(f,V,w){
    b <- coef(f); L <- setNames(numeric(length(b)),names(b))
    stopifnot(all(names(w) %in% names(b))); L[names(w)] <- w
    est <- sum(L*b); se <- sqrt(drop(t(L)%*%V%*%L))
    lo <- est-qnorm(.975)*se; hi <- est+qnorm(.975)*se
    c(log_beta=est,se=se,pct=100*expm1(est),low=100*expm1(lo),high=100*expm1(hi),
      p=2*pnorm(-abs(est/se)),n=nobs(f),r2=summary(f)$r.squared)
  }
  row <- function(model,y,category,f,V,w){
    data.frame(model=model,outcome=y,contrast=category,as.list(term(f,V,w)),check.names=FALSE)
  }
  outrows <- list(); jj<-0L
  add <- function(model,y,category,f,V,w){
    jj<<-jj+1L;outrows[[jj]]<<-row(model,y,category,f,V,w)
  }
  outs <- c(ys="Metro",yb="Bus",ratio="Metro/Bus")
  for(y in names(outs)){
    f <- simple(y,x); V <- hac(f,x$date)
    for(z in c("light","heavy"))
      add("Principal",outs[[y]],z,f,V,setNames(1,paste0("rain",z)))
    int <- simple(y,x,paste(main,"+ I((rain=='light')*weekend) + I((rain=='heavy')*weekend)"))
    Vi <- hac(int,x$date)
    wn <- grep("I.*heavy.*weekend",names(coef(int)),value=TRUE)
    stopifnot(length(wn)==1)
    add("Interacción",outs[[y]],"heavy_weekday",int,Vi,c(rainheavy=1))
    add("Interacción",outs[[y]],"heavy_weekend",int,Vi,c(rainheavy=1,setNames(1,wn)))
    add("Interacción",outs[[y]],"heavy_diff_weekend",int,Vi,setNames(1,wn))
  }
  for (y in c("ys","yb")) {
    fraw <- simple(y,x,"rain")
    add("Sin controles",outs[[y]],"heavy",fraw,hac(fraw,x$date),c(rainheavy=1))
    f <- simple(y,x)
    for (lag in c(14L,28L))
      add(paste0("HAC ",lag),outs[[y]],"heavy",f,hac(f,x$date,lag),c(rainheavy=1))
    for (k in c(5,15)){
      alt<-x; alt$rain<-rains(alt$PRCP,k)
      f <- simple(y,alt)
      add(paste0("Umbral ",k," mm"),outs[[y]],"heavy",f,hac(f,alt$date),c(rainheavy=1))
    }
    alt <- droplevels(x[x$snow==0 & x$extra==0,])
    f <- simple(y,alt,sub(" \\+ snow$","",main))
    add("Sin nieve ni vísperas",outs[[y]],"heavy",f,hac(f,alt$date),c(rainheavy=1))
    alt <- droplevels(x[x$PRCP < max(x$PRCP),])
    f <- simple(y,alt)
    add("Sin precipitación máxima",outs[[y]],"heavy",f,hac(f,alt$date),c(rainheavy=1))
  }
  results<-do.call(rbind,outrows)
  write.csv(results,file.path(out,"coeficientes.csv"),row.names=FALSE,fileEncoding="UTF-8")
  rs <- results[results$model=="Principal" & results$contrast=="heavy",]
  stopifnot(abs(rs$log_beta[1]-rs$log_beta[2]-rs$log_beta[3])<1e-9)
  desc <- aggregate(cbind(count.Subway,count.Bus)~rain+dow,x,mean)
  desc$n<-as.integer(mapply(function(a,b) sum(x$rain==a & x$dow==b),desc$rain,desc$dow))
  write.csv(desc,file.path(out,"descriptivas.csv"),row.names=FALSE,fileEncoding="UTF-8")
  describe <- data.frame(n=nrow(x),from=min(x$date),to=max(x$date),calendar_days=NROW(x),
                         dry=sum(x$rain=="dry"),light=sum(x$rain=="light"),
                         heavy=sum(x$rain=="heavy"),snow=sum(x$snow==1),
                         holiday=sum(x$holiday==1),months=nlevels(x$month),
                         subway_mean=mean(x$count.Subway),bus_mean=mean(x$count.Bus),
                         max_precip=max(x$PRCP),max_precip_date=x$date[which.max(x$PRCP)])
  write.csv(describe,file.path(out,"controles.csv"),row.names=FALSE)
  sessions <- capture.output(sessionInfo())
  writeLines(sessions,file.path(out,"entorno_R.txt"))
  residual <- data.frame(date=x$date,metro=resid(simple("ys",x)),bus=resid(simple("yb",x)))
  write.csv(residual,file.path(out,"residuos.csv"),row.names=FALSE)
  invisible(results)
}
if (sys.nframe()==0L) {
  args<-commandArgs(trailingOnly=TRUE)
  run_case(if(length(args)) args[1] else ".")
}

