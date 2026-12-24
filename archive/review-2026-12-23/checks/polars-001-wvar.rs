// reads "dtype window min_samples center;w,..;v,..", prints the weighted rolling variances of the public kernel
use std::io::BufRead;
use polars_arrow::array::PrimitiveArray;
use polars_compute::rolling::no_nulls::rolling_var;
macro_rules! run { ($t:ty, $v:expr, $n:expr, $m:expr, $c:expr, $w:expr) => {{
    let v: Vec<$t> = $v.iter().map(|x: &f64| *x as $t).collect();
    let a = rolling_var::<$t>(&v, $n, $m, $c, Some(&$w), None).unwrap();
    let a = a.as_any().downcast_ref::<PrimitiveArray<$t>>().unwrap();
    a.into_iter().map(|x| match x { Some(x) => format!("{:e}", x), None => "null".into() }).collect::<Vec<_>>().join(",")
}}}
fn main() {
    let f = |s: &str| s.split(',').map(|x| x.parse::<f64>().unwrap()).collect::<Vec<f64>>();
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap(); let p: Vec<&str> = l.split(';').collect(); let h: Vec<&str> = p[0].split(' ').collect();
        let (n, m, c) = (h[1].parse().unwrap(), h[2].parse().unwrap(), h[3] == "1"); let (w, v) = (f(p[1]), f(p[2]));
        println!("{}", if h[0] == "f4" { run!(f32, v, n, m, c, w) } else { run!(f64, v, n, m, c, w) });
    }
}
