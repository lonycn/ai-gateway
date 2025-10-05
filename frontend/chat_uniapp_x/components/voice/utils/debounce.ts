export default function debounce(
    fn: (...args: any[]) => void,
    delay: number
): (...args: any[]) => void {
    let _timeout = null;
    return (...args: any[]) => {
        const context = this;
        if (_timeout) {
            clearTimeout(_timeout);
        }

        _timeout = setTimeout(() => {
            fn && fn.call(context, ...args);
        }, delay);
    };
}
